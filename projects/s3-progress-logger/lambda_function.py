import json
import boto3
from boto3.dynamodb.conditions import Key
from decimal import Decimal
from datetime import datetime, timedelta

# Initialize DynamoDB resource
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ProgressTracker')

def decimal_default(obj):
    """JSON serializer for objects not serializable by default json code"""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError

def lambda_handler(event, context):
    """
    AWS Lambda handler for progress tracker API
    Supports CORS and multiple endpoints
    """
    
    # Enable CORS
    headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
    }
    
    # Handle preflight OPTIONS request
    if event['httpMethod'] == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': headers,
            'body': ''
        }
    
    try:
        # Get the path to determine which endpoint was called
        path = event.get('path', '')
        
        if path == '/api/items':
            return get_all_items(headers)
        elif path == '/api/latest':
            return get_latest_progress(headers)
        elif path.startswith('/api/item/'):
            item_id = path.split('/')[-1]
            return get_item_history(item_id, headers)
        elif path == '/api/combined':
            return get_combined_data(headers)
        else:
            return {
                'statusCode': 404,
                'headers': headers,
                'body': json.dumps({'error': 'Endpoint not found'})
            }
            
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }

def get_all_items(headers):
    """Get all unique item IDs"""
    response = table.scan(ProjectionExpression='ItemID')
    item_ids = sorted(set(item['ItemID'] for item in response['Items']))
    
    return {
        'statusCode': 200,
        'headers': headers,
        'body': json.dumps({'items': item_ids})
    }

def get_latest_progress(headers):
    """Get latest progress for all items"""
    response = table.scan()
    items = response['Items']
    
    # Find latest entry for each item
    latest_entries = {}
    for item in items:
        item_id = item['ItemID']
        timestamp = item['Timestamp']
        if (item_id not in latest_entries) or (timestamp > latest_entries[item_id]['Timestamp']):
            latest_entries[item_id] = item
    
    # Sort by progress percentage (descending)
    latest_progress = sorted(latest_entries.values(), 
                           key=lambda x: x['ProgressPercentage'], 
                           reverse=True)
    
    return {
        'statusCode': 200,
        'headers': headers,
        'body': json.dumps({'latest_progress': latest_progress}, default=decimal_default)
    }

def get_item_history(item_id, headers):
    """Get full history for a specific item"""
    response = table.query(
        KeyConditionExpression=Key('ItemID').eq(item_id)
    )
    
    items = sorted(response['Items'], key=lambda x: x['Timestamp'])
    
    return {
        'statusCode': 200,
        'headers': headers,
        'body': json.dumps({'item_id': item_id, 'history': items}, default=decimal_default)
    }

def get_combined_data(headers):
    """Get data for combined multi-task visualization"""
    response = table.scan()
    items = response['Items']
    
    # Group by ItemID
    grouped_data = {}
    for item in items:
        item_id = item['ItemID']
        if item_id not in grouped_data:
            grouped_data[item_id] = []
        grouped_data[item_id].append({
            'timestamp': item['Timestamp'],
            'progress': float(item['ProgressPercentage'])
        })
    
    # Sort each item's data by timestamp
    for item_id in grouped_data:
        grouped_data[item_id].sort(key=lambda x: x['timestamp'])
    
    return {
        'statusCode': 200,
        'headers': headers,
        'body': json.dumps({'combined_data': grouped_data})
    }
