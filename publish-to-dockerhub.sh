#!/bin/bash
# Script to publish InternTrack to Docker Hub
# Usage: ./publish-to-dockerhub.sh <dockerhub-username> <version>
# Example: ./publish-to-dockerhub.sh shayanagha 1.0.0

set -e

DOCKERHUB_USERNAME=${1:-shayanagha}
VERSION=${2:-1.0.0}

echo "🐳 Publishing InternTrack to Docker Hub"
echo "   Username: $DOCKERHUB_USERNAME"
echo "   Version: $VERSION"
echo ""

# Check if logged in to Docker Hub
if ! docker info | grep -q "Username: $DOCKERHUB_USERNAME"; then
    echo "⚠️  Not logged in to Docker Hub as $DOCKERHUB_USERNAME"
    echo "   Run: docker login"
    exit 1
fi

# Build the image
echo "📦 Building Docker image..."
docker compose build web

# Tag with version and latest
echo "🏷️  Tagging images..."
docker tag intern-track-web $DOCKERHUB_USERNAME/interntrack:$VERSION
docker tag intern-track-web $DOCKERHUB_USERNAME/interntrack:latest

# Get major.minor version (e.g., 1.0 from 1.0.0)
MAJOR_MINOR=$(echo $VERSION | cut -d. -f1,2)
docker tag intern-track-web $DOCKERHUB_USERNAME/interntrack:$MAJOR_MINOR

# Push all tags
echo "⬆️  Pushing to Docker Hub..."
docker push $DOCKERHUB_USERNAME/interntrack:$VERSION
docker push $DOCKERHUB_USERNAME/interntrack:$MAJOR_MINOR
docker push $DOCKERHUB_USERNAME/interntrack:latest

echo ""
echo "✅ Successfully published to Docker Hub!"
echo ""
echo "📋 Published tags:"
echo "   - $DOCKERHUB_USERNAME/interntrack:$VERSION"
echo "   - $DOCKERHUB_USERNAME/interntrack:$MAJOR_MINOR"
echo "   - $DOCKERHUB_USERNAME/interntrack:latest"
echo ""
echo "🌐 View on Docker Hub:"
echo "   https://hub.docker.com/r/$DOCKERHUB_USERNAME/interntrack"
echo ""
echo "📝 Users can now deploy with:"
echo "   docker pull $DOCKERHUB_USERNAME/interntrack:latest"
echo "   docker compose -f docker-compose.hub.yml up -d"
