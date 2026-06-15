from rest_framework import serializers
from .models import Message


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.username', read_only=True)
    receiver_name = serializers.CharField(source='receiver.username', read_only=True)

    class Meta:
        model = Message
        fields = [
            'id',
            'sender',
            'receiver',
            'sender_name',
            'receiver_name',
            'message_text',
            'is_read',
            'created_at',
        ]
        read_only_fields = ['sender', 'is_read', 'created_at']


class SendMessageSerializer(serializers.Serializer):
    receiver_id = serializers.IntegerField()
    message_text = serializers.CharField()