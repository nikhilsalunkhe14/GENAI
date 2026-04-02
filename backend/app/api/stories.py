"""
Stories API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from bson import ObjectId
from typing import List
from datetime import datetime
import csv
import io
from app.models.schemas import StoryCreate, StoryResponse, StoryReview
from app.core.exceptions import StoryNotFoundException
from app.core.database import db_manager
from app.services.auth import get_current_user
from app.services.pii_masking import get_pii_service
from app.services.story_generation import story_service, PromptGallery
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/stories", tags=["stories"])


@router.get("/prompts")
async def get_prompt_gallery() -> dict:
    """
    Get available prompt templates and their information.
    
    Returns:
        Dictionary with prompt gallery information
    """
    return {
        "prompts": PromptGallery.get_prompt_info(),
        "available_lengths": PromptGallery.get_available_lengths()
    }


@router.post("", response_model=StoryResponse, status_code=status.HTTP_201_CREATED)
async def ingest_story(
    story_data: StoryCreate,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Ingest raw data and generate impact story.
    
    Args:
        story_data: Raw story text and metadata
        current_user: Authenticated user
        
    Returns:
        Generated story with metadata
    """
    # Validate consent
    if not story_data.consent:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Participant consent is required to process story data"
        )
    
    db = db_manager.get_db()
    
    # Mask PII (lazy-instantiated)
    pii_service = get_pii_service()
    masked_text = pii_service.mask_text(story_data.raw_text)
    logger.info(f"PII masking completed for story ingestion")
    
    # Generate narrative
    generated_narrative = story_service.generate_narrative(masked_text, story_data.region, story_data.length)
    
    # Store in database
    story_doc = {
        "raw_text": story_data.raw_text,
        "masked_text": masked_text,
        "generated_narrative": generated_narrative,
        "region": story_data.region or "Unknown",
        "status": "pending",
        "created_at": datetime.utcnow(),
        "user_id": current_user["email"],
        "consent": story_data.consent,
    }
    
    result = await db.stories.insert_one(story_doc)
    story_doc["_id"] = str(result.inserted_id)
    
    logger.info(f"Story created: {result.inserted_id} by {current_user['email']}")
    
    return story_doc


@router.post("/batch", status_code=status.HTTP_201_CREATED)
async def ingest_stories_batch(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Batch ingest stories from CSV file.
    
    Flexible CSV format supported:
    - Required: Any text column (raw_text, story, text, content, narrative)
    - Optional: Any region column (region, location, country, geographic_region)
    - Optional: Any length column (length, word_count, size)
    
    Examples:
    raw_text,region
    story,location,length
    text,country,word_count
    content,geographic_region,size
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be CSV")
    
    content = await file.read()
    csv_reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
    
    db = db_manager.get_db()
    pii_service = get_pii_service()
    inserted_count = 0
    
    for row in csv_reader:
        # Flexible column mapping - handle different CSV formats
        raw_text = (
            row.get('raw_text', '').strip() or
            row.get('story', '').strip() or
            row.get('text', '').strip() or
            row.get('content', '').strip() or
            row.get('narrative', '').strip()
        )
        
        region = (
            row.get('region', '').strip() or
            row.get('location', '').strip() or
            row.get('country', '').strip() or
            row.get('geographic_region', '').strip() or
            None
        )
        
        length = (
            row.get('length', '').strip() or
            row.get('word_count', '').strip() or
            row.get('size', '').strip() or
            "200"  # default
        )
        
        if not raw_text:
            continue
        
        # Mask PII
        masked_text = pii_service.mask_text(raw_text)
        
        # Generate narrative
        generated_narrative = story_service.generate_narrative(masked_text, region)
        
        # Store
        story_doc = {
            "raw_text": raw_text,
            "masked_text": masked_text,
            "generated_narrative": generated_narrative,
            "region": region or "Unknown",
            "status": "pending",
            "created_at": datetime.utcnow(),
            "user_id": current_user["email"],
        }
        
        await db.stories.insert_one(story_doc)
        inserted_count += 1
    
    logger.info(f"Batch ingested {inserted_count} stories by {current_user['email']}")
    
    return {"message": f"Successfully ingested {inserted_count} stories"}


@router.get("", response_model=List[StoryResponse])
async def list_stories(
    current_user: dict = Depends(get_current_user),
    region: str = Query(None, description="Filter by region"),
    status: str = Query(None, regex="^(pending|approved|rejected)$", description="Filter by status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
) -> list:
    """
    Get user's stories with optional filters.
    
    Args:
        current_user: Authenticated user
        region: Optional region filter
        status: Optional status filter
        skip: Pagination skip
        limit: Pagination limit
        
    Returns:
        List of stories
    """
    db = db_manager.get_db()
    
    query = {"user_id": current_user["email"]}
    if region:
        query["region"] = region
    if status:
        query["status"] = status
    
    cursor = db.stories.find(query).skip(skip).limit(limit).sort("created_at", -1)
    stories = await cursor.to_list(None)
    
    # Convert ObjectIds to strings for JSON serialization
    for story in stories:
        if "_id" in story:
            story["_id"] = str(story["_id"])
    
    return stories


@router.get("/{story_id}", response_model=StoryResponse)
async def get_story(
    story_id: str,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """Get a specific story."""
    db = db_manager.get_db()
    
    try:
        object_id = ObjectId(story_id)
    except:
        raise StoryNotFoundException(story_id)
    
    story = await db.stories.find_one({
        "_id": object_id,
        "user_id": current_user["email"],
    })
    
    if not story:
        raise StoryNotFoundException(story_id)
    
    # Convert ObjectId to string for JSON serialization
    if "_id" in story:
        story["_id"] = str(story["_id"])
    
    return story


@router.put("/{story_id}", response_model=StoryResponse)
async def update_story(
    story_id: str,
    update_data: dict,  # Allow partial updates
    current_user: dict = Depends(get_current_user),
) -> dict:
    """Update a story (e.g., edit narrative)."""
    db = db_manager.get_db()
    
    try:
        object_id = ObjectId(story_id)
    except:
        raise StoryNotFoundException(story_id)
    
    # Check ownership
    existing = await db.stories.find_one({
        "_id": object_id,
        "user_id": current_user["email"],
    })
    if not existing:
        raise StoryNotFoundException(story_id)
    
    # Update only allowed fields
    allowed_fields = {"generated_narrative"}
    update_dict = {k: v for k, v in update_data.items() if k in allowed_fields}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No valid fields to update")
    
    await db.stories.update_one(
        {"_id": object_id},
        {"$set": update_dict}
    )
    
    # Return updated story
    updated = await db.stories.find_one({"_id": object_id})
    
    # Convert ObjectId to string for JSON serialization
    if "_id" in updated:
        updated["_id"] = str(updated["_id"])
    
    return updated


@router.put("/{story_id}/review", response_model=StoryResponse)
async def review_story(
    story_id: str,
    review_data: StoryReview,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Review and approve/reject a story.
    
    Args:
        story_id: Story ID to review
        review_data: Review status (approved/rejected)
        current_user: Authenticated user
        
    Returns:
        Updated story
    """
    db = db_manager.get_db()
    
    try:
        object_id = ObjectId(story_id)
    except:
        raise StoryNotFoundException(story_id)
    
    result = await db.stories.find_one_and_update(
        {
            "_id": object_id,
            "user_id": current_user["email"],
        },
        {"$set": {"status": review_data.status}},
        return_document=True,
    )
    
    if not result:
        raise StoryNotFoundException(story_id)
    
    logger.info(f"Story reviewed: {story_id} - Status: {review_data.status}")
    
    # Convert ObjectId to string for JSON serialization
    if "_id" in result:
        result["_id"] = str(result["_id"])
    
    return result


@router.get("/{story_id}/download")
async def download_story(
    story_id: str,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """Download story as text."""
    db = db_manager.get_db()
    
    try:
        object_id = ObjectId(story_id)
    except:
        raise StoryNotFoundException(story_id)
    
    story = await db.stories.find_one({
        "_id": object_id,
        "user_id": current_user["email"],
    })
    
    if not story:
        raise StoryNotFoundException(story_id)
    
    return {
        "filename": f"story_{story_id}.txt",
        "content": story["generated_narrative"],
    }