ROLE_SUPERUSER = "superuser"
ROLE_ADMIN = "admin/developer"
ROLE_PIC = "pic"
ROLE_AUDITOR = "auditor"

ADMIN_ROLES = {ROLE_SUPERUSER, ROLE_ADMIN}
READ_ROLES = {ROLE_SUPERUSER, ROLE_ADMIN, ROLE_PIC, ROLE_AUDITOR}


def can_manage(role: str) -> bool:
    return role in ADMIN_ROLES


def can_read(role: str) -> bool:
    return role in READ_ROLES
