import argparse
import requests
from flask import Flask, request, Response
import threading

app = Flask(__name__)
cache = {}
origin_server = ""

# Headers that should NOT be forwarded back to client
hop_by_hop_headers = {
    'transfer-encoding',
    'connection',
    'keep-alive',
    'proxy-authenticate',
    'proxy-authorization',
    'te',
    'trailer',
    'upgrade'
}

def start_proxy_server(port, origin):
    global origin_server
    origin_server = origin.rstrip('/')  # Remove trailing slash
    app.run(port=port)

@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def proxy(path):
    global cache

    url = f"{origin_server}/{path}"
    cache_key = (request.method, url)

    if cache_key in cache:
        cached_response = cache[cache_key]
        print(f"[CACHE HIT] {url}")
        return Response(
            cached_response['content'],
            status=cached_response['status_code'],
            headers={**cached_response['headers'], "X-Cache": "HIT"}
        )

    print(f"[CACHE MISS] {url}")
    try:
        # Forward headers except 'host'
        headers = {key: value for key, value in request.headers if key.lower() != 'host'}

        # Forward the request
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            data=request.get_data(),
            params=request.args,
        )

        # Clean response headers
        response_headers = {
            k: v for k, v in resp.headers.items()
            if k.lower() not in hop_by_hop_headers
        }

        # Store in cache
        cache[cache_key] = {
            'content': resp.content,
            'status_code': resp.status_code,
            'headers': response_headers
        }

        return Response(resp.content, status=resp.status_code, headers={**response_headers, "X-Cache": "MISS"})

    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to forward request: {e}")
        return Response("Error forwarding request to origin.", status=502)

def clear_cache():
    global cache
    cache.clear()
    print("Cache cleared successfully.")

def main():
    parser = argparse.ArgumentParser(description="Caching Proxy Server")
    parser.add_argument('--port', type=int, help="Port number to run the proxy server")
    parser.add_argument('--origin', type=str, help="Origin server to forward requests to")
    parser.add_argument('--clear-cache', action='store_true', help="Clear the cache")

    args = parser.parse_args()

    if args.clear_cache:
        clear_cache()
    elif args.port and args.origin:
        print(f"Proxy running at http://localhost:{args.port} forwarding to {args.origin}")
        server_thread = threading.Thread(target=start_proxy_server, args=(args.port, args.origin))
        server_thread.start()
    else:
        print("Error: Both --port and --origin are required to start the proxy server.")

if __name__ == "__main__":
    main()
