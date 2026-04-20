from rest_framework import permissions

class IsOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        
        owner = getattr(obj, 'owner', None) or getattr(obj, 'user', None)
        

        return owner == request.user

class IsCourseOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        if hasattr(obj, 'course'):
            return obj.course.owner == request.user
        if hasattr(obj, 'module'):
            return obj.module.course.owner == request.user
            
        return False
