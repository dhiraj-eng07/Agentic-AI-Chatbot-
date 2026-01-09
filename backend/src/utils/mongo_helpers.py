"""
MongoDB helper functions
"""
from typing import Any, Dict, List, Optional
from bson import ObjectId
from datetime import datetime
import json

class JSONEncoder(json.JSONEncoder):
    """Custom JSON encoder for MongoDB objects"""
    def default(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

def serialize_mongo_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Serialize MongoDB document for JSON response"""
    if doc is None:
        return None
    
    result = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, datetime):
            result[key] = value.isoformat()
        elif isinstance(value, dict):
            result[key] = serialize_mongo_doc(value)
        elif isinstance(value, list):
            result[key] = [serialize_mongo_doc(item) if isinstance(item, dict) else item for item in value]
        else:
            result[key] = value
    
    return result

def build_query_filters(
    filters: Dict[str, Any],
    allowed_fields: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Build MongoDB query from filters
    """
    query = {}
    
    for field, value in filters.items():
        if allowed_fields and field not in allowed_fields:
            continue
        
        if value is None:
            continue
        
        # Handle special query operators
        if isinstance(value, dict) and len(value) == 1:
            operator = list(value.keys())[0]
            operator_value = value[operator]
            
            if operator == "in" and isinstance(operator_value, list):
                query[field] = {"$in": operator_value}
            elif operator == "nin" and isinstance(operator_value, list):
                query[field] = {"$nin": operator_value}
            elif operator == "gt":
                query[field] = {"$gt": operator_value}
            elif operator == "gte":
                query[field] = {"$gte": operator_value}
            elif operator == "lt":
                query[field] = {"$lt": operator_value}
            elif operator == "lte":
                query[field] = {"$lte": operator_value}
            elif operator == "ne":
                query[field] = {"$ne": operator_value}
            elif operator == "regex":
                query[field] = {"$regex": operator_value, "$options": "i"}
            else:
                query[field] = value
        else:
            query[field] = value
    
    return query

def paginate_results(
    cursor,
    page: int = 1,
    page_size: int = 20,
    sort_field: str = "created_at",
    sort_order: int = -1
) -> Dict[str, Any]:
    """
    Paginate MongoDB cursor results
    """
    skip = (page - 1) * page_size
    
    # Get total count
    total = cursor.count()
    
    # Apply pagination
    items = cursor.sort(sort_field, sort_order).skip(skip).limit(page_size)
    
    # Calculate pagination metadata
    total_pages = (total + page_size - 1) // page_size
    has_next = page < total_pages
    has_prev = page > 1
    
    return {
        "items": items,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
            "has_next": has_next,
            "has_prev": has_prev
        }
    }

def create_text_index(collection, fields: List[str], weights: Optional[Dict[str, int]] = None):
    """
    Create text index for full-text search
    """
    index_fields = {field: "text" for field in fields}
    
    if weights:
        index_fields["weights"] = weights
    
    collection.create_index([(field, "text") for field in fields], weights=weights)

def aggregate_pipeline(
    match: Optional[Dict[str, Any]] = None,
    group: Optional[Dict[str, Any]] = None,
    sort: Optional[Dict[str, Any]] = None,
    limit: Optional[int] = None,
    skip: Optional[int] = None,
    project: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """
    Build MongoDB aggregation pipeline
    """
    pipeline = []
    
    if match:
        pipeline.append({"$match": match})
    
    if group:
        pipeline.append({"$group": group})
    
    if sort:
        pipeline.append({"$sort": sort})
    
    if skip:
        pipeline.append({"$skip": skip})
    
    if limit:
        pipeline.append({"$limit": limit})
    
    if project:
        pipeline.append({"$project": project})
    
    return pipeline