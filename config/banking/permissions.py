from rest_framework.permissions import BasePermission


class IsAccountOwner(BasePermission):
    """
    Allow access only to the owner of a bank account.
    """

    message = "You do not have permission to access this bank account."

    def has_object_permission(self, request, view, obj):
        return obj.owner_id == request.user.id