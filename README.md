# Caching Proxy Server

This project was built to fulfill the [Caching Proxy Project](https://roadmap.sh/projects/caching-server) from roadmap.sh.

## Project Requirements

### CLI-Based Server Launch

Users can start the caching proxy server using the following command:

```bash
caching-proxy --port <number> --origin <url>

**Example:**
```bash
caching-proxy --port 3000 --origin http://dummyjson.com
This starts the proxy on port 3000 and forwards all requests to the origin server at http://dummyjson.com.

**Caching Behavior**
The proxy forwards incoming HTTP requests to the specified origin server.
The responses are cached based on the full request URL (including path and query parameters).
On subsequent requests to the same URL, the response is served from the cache instead of hitting the origin again.

**Example:**
First request:
http://localhost:3000/products → Forwarded to origin and stored in cache.
Second request:
http://localhost:3000/products → Response served from cache.

**Custom Headers**
Each response includes a custom header to indicate the source of the data:
X-Cache: HIT → Response was served from cache.
X-Cache: MISS → Response was fetched from the origin server.

**Cache Clearing Command**
You can clear the entire cache using:
```bash
caching-proxy --clear-cache
This is useful for testing or development when you want to reset the cached data.

**How to Run**
Install dependencies:
```bash
npm install
Start the caching proxy server:
```bash
node index.js --port 3000 --origin http://dummyjson.com
Test with curl or browser:
```bash
curl http://localhost:3000/products

**What You Learn**
By building this project, you’ll gain an understanding of:
How caching works at the proxy level
Efficient request forwarding
Using custom headers for observability
Building CLI tools using Node.js

**Inspiration**
Project Idea: roadmap.sh caching proxy server
