import jwt
from django.http import JsonResponse

SECRET_KEY = 'IjsqHD37eHcV2uaHtOzzZwGHXZx0+hUsEnVorkxLNsg='
class JWTAuthenticationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        
        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return JsonResponse({"error": "Token missing or invalid"}, status=401)
        
        # token = self.get_jwt_from_request(request)
        token = auth_header.split(" ")[1]
        if token:
            try:
                # payload = jwt.decode(token, SECRET_KEY, algorithms=["HmacSha256"])
                payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"], options={"verify_aud": False})
                request.jwt_payload = payload  # Attach payload to request object
                # return JsonResponse({"message": "Access granted", "data": payload})
            except jwt.ExpiredSignatureError:
                return JsonResponse({"error": "Token has expired"}, status=401)
            except jwt.exceptions.InvalidAlgorithmError:
                return JsonResponse({"error": "Invalid algorithm used in JWT"}, status=401)
            except jwt.exceptions.DecodeError:
                return JsonResponse({"error": "JWT decoding failed"}, status=401)
            except jwt.InvalidTokenError as e:
                return JsonResponse({"error": "Invalid token: "+token ,"messgae": str(e) }, status=401)

        return self.get_response(request)

    def get_jwt_from_request(self, request):
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            return auth_header.split(" ")[1]
        return None
