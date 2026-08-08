from django.contrib import admin
from .models import ChatRoom, Message

class MessageInline(admin.TabularInline):

    model = Message
    extra = 0 # Do not show empty placeholder rows by default
    readonly_fields = ('sender', 'text', 'created_at') # Prevent accidental edits to user messages
    can_delete = True


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):

    list_display = ('id', 'user1', 'user2', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user1__username', 'user2__username', 'user1__email', 'user2__email')
    inlines = [MessageInline] # Embeds messages history inside the room detail page


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):

    list_display = ('id', 'room', 'sender', 'get_short_text', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('sender__username', 'text', 'room__id')
    readonly_fields = ('created_at',)

    def get_short_text(self, obj):

        if len(obj.text) > 50:
            return f"{obj.text[:50]}..."
        return obj.text
    get_short_text.short_description = 'Message Text' # Column header name in admin list