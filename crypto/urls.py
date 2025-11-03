from django.urls import path, include
from rest_framework.routers import DefaultRouter
from crypto import views

router = DefaultRouter()

urlpatterns = [
    # Contact management
    path('contacts/', views.ContactListCreateView.as_view(), name='contact-list-create'),
    path('contacts/<uuid:pk>/', views.ContactDetailView.as_view(), name='contact-detail'),
    
    # File management
    path('files/upload/', views.FileUploadView.as_view(), name='file-upload'),
    path('files/', views.FileListView.as_view(), name='file-list'),
    path('files/download/', views.FileDownloadView.as_view(), name='file-download'),
    
    # Message management
    path('messages/send/', views.MessageSendView.as_view(), name='message-send'),
    path('messages/', views.MessageListView.as_view(), name='message-list'),
    path('messages/<uuid:pk>/', views.MessageDetailView.as_view(), name='message-detail'),
    path('messages/<uuid:pk>/decrypt/', views.MessageDecryptView.as_view(), name='message-decrypt'),
    
    # File sharing
    path('shares/', views.FileShareView.as_view(), name='file-share'),
    path('shares/list/', views.FileShareListView.as_view(), name='file-share-list'),
    
    # Group management
    path('groups/', views.GroupListCreateView.as_view(), name='group-list-create'),
    path('groups/<uuid:pk>/', views.GroupDetailView.as_view(), name='group-detail'),
    path('groups/<uuid:group_id>/members/', views.GroupMembershipView.as_view(), name='group-membership'),
    
    # Key management
    path('keys/generate/', views.KeyGenerateView.as_view(), name='key-generate'),
    path('keys/decrypt/', views.KeyDecryptView.as_view(), name='key-decrypt'),
    path('keys/update/', views.PublicKeyUpdateView.as_view(), name='public-key-update'),
    path('keys/revert/', views.PublicKeyRevertView.as_view(), name='public-key-revert'),
    path('keys/versions/', views.KeyVersionListView.as_view(), name='key-version-list'),
    
    # Audit trail
    path('audit/', views.AuditLogListView.as_view(), name='audit-log-list'),
    path('audit/verify/', views.verify_audit_trail, name='audit-verify'),
    
    # Dashboard statistics
    path('dashboard/stats/', views.dashboard_stats, name='dashboard-stats'),
]
