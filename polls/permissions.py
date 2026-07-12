from rest_framework import permissions

# Read for everyone (including anonymous); write only for the poll owner or a manager
class IsOwnerOrManagerOrReadOnly(permissions.BasePermission):
    message = "Solo il proprietario del sondaggio o un manager può eseguire questa azione."

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if not request.user.is_authenticated:
            return False
        return obj.owner == request.user or request.user.is_manager()

# No public access: poll owner or manager only (used for close/)
class IsOwnerOrManager(permissions.BasePermission):
    message = "Solo il proprietario del sondaggio o un manager può chiuderlo/riaprirlo."

    def has_object_permission(self, request, view, obj):
        return request.user.is_authenticated and (
            obj.owner == request.user or request.user.is_manager()
        )
