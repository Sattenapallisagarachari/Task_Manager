#!/bin/bash
# GitHub Setup Script for Task Manager

echo "🚀 Task Manager - GitHub Setup Script"
echo "======================================"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

echo "📦 Initializing Git repository..."
git init

echo "📝 Adding all files..."
git add .

echo "💾 Creating initial commit..."
git commit -m "Initial commit: Django Task Manager - Full-Stack Team Collaboration Platform"

echo ""
echo "✅ Repository initialized!"
echo ""
echo "Next steps:"
echo "1. Create a repository on GitHub (https://github.com/new)"
echo "2. Run:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/Task-Manager.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "3. Go to Railway (https://railway.app)"
echo "4. Click 'New Project' → 'Deploy from GitHub'"
echo "5. Connect your GitHub account and select this repo"
echo ""
echo "📚 Documentation:"
echo "   - README.md - Complete project documentation"
echo "   - QUICKSTART.md - Quick setup and testing guide"
echo "   - DEPLOYMENT.md - Detailed deployment instructions"
echo ""
