
import profile
from urllib import request

from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import UserProfile

class RoleBasedPermission(BasePermission):
    """
    Allows authenticated users to read data.
    Restricts write operations based on their assigned role.
    """

    write_roles = ()
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

    # Django superusers have full API access.
        if request.user.is_superuser:
            return True

    # Regular users must have a profile.
        profile = getattr(request.user, "profile", None)

        if not profile:
            return False

    # All assigned roles can read data.
        if request.method in SAFE_METHODS:
            return True

    # Only authorized roles can modify data.
        return profile.role in self.write_roles

    

class ProductPermission(RoleBasedPermission):
    write_roles = (
        UserProfile.Role.ADMIN,
        UserProfile.Role.PHARMACIST,
    )

class StockPermission(RoleBasedPermission):
    write_roles = (
        UserProfile.Role.ADMIN,
        UserProfile.Role.PHARMACIST,
        UserProfile.Role.INVENTORY_STAFF,
    )

class OrderPermission(RoleBasedPermission):
    write_roles = (
        UserProfile.Role.ADMIN,
        UserProfile.Role.PHARMACIST,
    )

class SupplierPermission(RoleBasedPermission):
    write_roles = (
        UserProfile.Role.ADMIN,
        UserProfile.Role.INVENTORY_STAFF,
    )

class CategoryPermission(RoleBasedPermission):
    write_roles = (
        UserProfile.Role.ADMIN,
    )