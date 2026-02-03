#!/bin/bash

# PCB Defect Detection - GitHub Setup Script
# This script helps you initialize and push your repository to GitHub

echo "🔍 PCB Defect Detection - GitHub Setup"
echo "======================================"
echo ""

# Step 1: Initialize git repository
echo "📁 Step 1: Initializing Git repository..."
git init
echo "✅ Git repository initialized"
echo ""

# Step 2: Add all files
echo "📝 Step 2: Adding files to staging..."
git add .
echo "✅ Files added to staging area"
echo ""

# Step 3: Create initial commit
echo "💾 Step 3: Creating initial commit..."
git commit -m "Initial commit: PCB Defect Detection System

- Added Streamlit web application with multi-image batch processing
- Implemented YOLOv26n model integration
- Created comprehensive analytics and visualization charts
- Added detailed README with statistics and use cases
- Included requirements.txt and project documentation
- Set up .gitignore and LICENSE files"
echo "✅ Initial commit created"
echo ""

# Step 4: Instructions for GitHub
echo "🌐 Step 4: Push to GitHub"
echo "======================================"
echo ""
echo "Now, follow these steps to push to GitHub:"
echo ""
echo "1. Go to GitHub and create a new repository:"
echo "   https://github.com/new"
echo ""
echo "2. Name your repository (e.g., 'pcb-defect-detection')"
echo ""
echo "3. Do NOT initialize with README, .gitignore, or license"
echo ""
echo "4. After creating the repository, run these commands:"
echo ""
echo "   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "Replace YOUR_USERNAME and YOUR_REPO_NAME with your actual values"
echo ""
echo "======================================"
echo "✅ Repository is ready to be pushed!"
