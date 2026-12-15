from rest_framework import permissions

class EsDuenoObjetoGuardian(permissions.BasePermission):
    """
    Permisos a nivel de objeto usando Django Guardian.
    Cualquier usuario autenticado puede leer (GET) o crear (POST),
    pero solo el creador con permisos asignados puede editar (PUT/PATCH) o borrar (DELETE).
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.method in ['PUT', 'PATCH']:
            return request.user.has_perm('api.change_producto', obj)
        if request.method == 'DELETE':
            return request.user.has_perm('api.delete_producto', obj)
        return False