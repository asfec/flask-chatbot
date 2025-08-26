from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Conversation, Message
from gemini_service import GeminiService

chat_bp = Blueprint('chat', __name__, url_prefix='/api/chat')
gemini_service = GeminiService()

@chat_bp.route('/conversations', methods=['GET'])
@jwt_required()
def get_conversations():
    """Lấy danh sách cuộc hội thoại của user"""
    try:
        user_id = get_jwt_identity()
        
        conversations = Conversation.query.filter_by(user_id=user_id)\
                                         .order_by(Conversation.updated_at.desc())\
                                         .all()
        
        return jsonify({
            'conversations': [conv.to_dict() for conv in conversations]
        }), 200
    
    except Exception as e:
        print(f"Get conversations error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi lấy danh sách hội thoại'}), 500

@chat_bp.route('/conversations/<int:conversation_id>', methods=['GET'])
@jwt_required()
def get_conversation(conversation_id):
    """Lấy chi tiết một cuộc hội thoại"""
    try:
        user_id = get_jwt_identity()
        
        conversation = Conversation.query.filter_by(
            id=conversation_id, 
            user_id=user_id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Cuộc hội thoại không tồn tại'}), 404
        
        return jsonify({
            'conversation': conversation.to_dict(include_messages=True)
        }), 200
    
    except Exception as e:
        print(f"Get conversation error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi lấy hội thoại'}), 500

@chat_bp.route('/conversations', methods=['POST'])
@jwt_required()
def create_conversation():
    """Tạo cuộc hội thoại mới"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('message'):
            return jsonify({'error': 'Tin nhắn không được để trống'}), 400
        
        message_content = data.get('message', '').strip()
        
        if not message_content:
            return jsonify({'error': 'Tin nhắn không được để trống'}), 400
        
        # Tạo title cho cuộc hội thoại
        title = gemini_service.generate_conversation_title(message_content)
        
        # Tạo cuộc hội thoại mới
        conversation = Conversation(
            user_id=user_id,
            title=title
        )
        db.session.add(conversation)
        db.session.flush()  # Để lấy ID của conversation
        
        # Thêm tin nhắn của user
        user_message = Message(
            conversation_id=conversation.id,
            content=message_content,
            is_user=True
        )
        db.session.add(user_message)
        
        # Sinh câu trả lời từ AI
        ai_response = gemini_service.generate_response(message_content)
        
        # Thêm tin nhắn của AI
        ai_message = Message(
            conversation_id=conversation.id,
            content=ai_response,
            is_user=False
        )
        db.session.add(ai_message)
        
        db.session.commit()
        
        return jsonify({
            'conversation': conversation.to_dict(include_messages=True)
        }), 201
    
    except Exception as e:
        db.session.rollback()
        print(f"Create conversation error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi tạo hội thoại'}), 500

@chat_bp.route('/conversations/<int:conversation_id>/messages', methods=['POST'])
@jwt_required()
def send_message(conversation_id):
    """Gửi tin nhắn trong cuộc hội thoại"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('message'):
            return jsonify({'error': 'Tin nhắn không được để trống'}), 400
        
        message_content = data.get('message', '').strip()
        
        if not message_content:
            return jsonify({'error': 'Tin nhắn không được để trống'}), 400
        
        # Kiểm tra conversation tồn tại và thuộc về user
        conversation = Conversation.query.filter_by(
            id=conversation_id,
            user_id=user_id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Cuộc hội thoại không tồn tại'}), 404
        
        # Thêm tin nhắn của user
        user_message = Message(
            conversation_id=conversation_id,
            content=message_content,
            is_user=True
        )
        db.session.add(user_message)
        
        # Lấy lịch sử hội thoại để có context
        messages = Message.query.filter_by(conversation_id=conversation_id)\
                               .order_by(Message.created_at)\
                               .all()
        
        conversation_history = [msg.to_dict() for msg in messages]
        
        # Sinh câu trả lời từ AI
        ai_response = gemini_service.generate_response(
            message_content, 
            conversation_history
        )
        
        # Thêm tin nhắn của AI
        ai_message = Message(
            conversation_id=conversation_id,
            content=ai_response,
            is_user=False
        )
        db.session.add(ai_message)
        
        # Cập nhật thời gian của conversation
        conversation.updated_at = db.func.now()
        
        db.session.commit()
        
        return jsonify({
            'user_message': user_message.to_dict(),
            'ai_message': ai_message.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        print(f"Send message error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi gửi tin nhắn'}), 500

@chat_bp.route('/conversations/<int:conversation_id>', methods=['DELETE'])
@jwt_required()
def delete_conversation(conversation_id):
    """Xóa cuộc hội thoại"""
    try:
        user_id = get_jwt_identity()
        
        conversation = Conversation.query.filter_by(
            id=conversation_id,
            user_id=user_id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Cuộc hội thoại không tồn tại'}), 404
        
        db.session.delete(conversation)
        db.session.commit()
        
        return jsonify({
            'message': 'Xóa cuộc hội thoại thành công'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        print(f"Delete conversation error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi xóa hội thoại'}), 500

@chat_bp.route('/conversations/<int:conversation_id>/title', methods=['PUT'])
@jwt_required()
def update_conversation_title(conversation_id):
    """Cập nhật tiêu đề cuộc hội thoại"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('title'):
            return jsonify({'error': 'Tiêu đề không được để trống'}), 400
        
        new_title = data.get('title', '').strip()
        
        if not new_title:
            return jsonify({'error': 'Tiêu đề không được để trống'}), 400
        
        if len(new_title) > 200:
            return jsonify({'error': 'Tiêu đề không được quá 200 ký tự'}), 400
        
        conversation = Conversation.query.filter_by(
            id=conversation_id,
            user_id=user_id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Cuộc hội thoại không tồn tại'}), 404
        
        conversation.title = new_title
        conversation.updated_at = db.func.now()
        db.session.commit()
        
        return jsonify({
            'message': 'Cập nhật tiêu đề thành công',
            'conversation': conversation.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        print(f"Update conversation title error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi cập nhật tiêu đề'}), 500
