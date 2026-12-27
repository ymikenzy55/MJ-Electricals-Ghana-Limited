"""Grant reports.view and sales.create permissions to all roles"""
from app.core.database import SessionLocal
from app.models import Permission, Role
from sqlalchemy import select

db = SessionLocal()
try:
    # Permissions needed for dashboard and sync
    permission_codes = ['reports.view', 'sales.create']
    
    for perm_code in permission_codes:
        perm = db.execute(select(Permission).where(Permission.code == perm_code)).scalar_one_or_none()
        if not perm:
            print(f'ERROR: {perm_code} permission does not exist in database')
            continue
        
        print(f'\nPermission found: {perm.code} (id: {perm.id})')
        
        # Find all roles that DON'T have this permission
        roles = db.execute(select(Role)).scalars().all()
        for role in roles:
            has_perm = perm in role.permissions
            status = "HAS" if has_perm else "MISSING"
            print(f'Role {role.name} (id: {role.id}): {status} {perm_code}')
            
            if not has_perm:
                # Grant the permission
                role.permissions.append(perm)
                print(f'  -> Added {perm_code} to {role.name}')
    
    db.commit()
    print('\nPermissions updated successfully!')
finally:
    db.close()
