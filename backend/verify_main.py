from app.main import app
import json

routes = []
for route in app.routes:
    if hasattr(route, "path"):
        routes.append(f"{route.methods} {route.path}")

print("EXISTING ROUTES:")
print("\n".join(sorted(routes)))
