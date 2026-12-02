#!/bin/bash
# PATCH: Force Frappe bench to work with Node.js 12
# ⚠️ UNSUPPORTED - No security updates, build may fail
# Run this ON YOUR BENCH SERVER: /home/frappe/frappe-bench

set -e

BENCH_PATH="/home/frappe/frappe-bench"
FRAPPE_APP="$BENCH_PATH/apps/frappe"

echo "⚠️  PATCHING FOR NODE.JS 12 - UNSUPPORTED, USE AT OWN RISK"
echo "=========================================================="

# 1. Check current Node version
echo "Current Node: $(node --version)"
if [[ $(node --version | sed 's/v//' | cut -d. -f1) -gt 12 ]]; then
    echo "❌ Node.js > 12 detected. This patch is for Node 12 only."
    exit 1
fi

# 2. Backup original package.json
cp "$FRAPPE_APP/package.json" "$FRAPPE_APP/package.json.node12.backup"
echo "✅ Backed up original package.json"

# 3. Patch frappe's package.json to use Node 12 compatible versions
cat > "$FRAPPE_APP/package.json" << 'EOF'
{
  "name": "frappe",
  "version": "13.0.0",
  "description": "Frappe Framework (Node 12 compatible fork)",
  "main": "rollup.config.js",
  "scripts": {
    "dev": "rollup -c -w",
    "production": "rollup -c --environment BUILD:production",
    "build": "node rollup/build.js",
    "test": "jest"
  },
  "devDependencies": {
    "@babel/core": "^7.12.0",
    "@babel/preset-env": "^7.12.0",
    "@rollup/plugin-babel": "^5.2.0",
    "@rollup/plugin-commonjs": "^17.0.0",
    "@rollup/plugin-node-resolve": "^11.0.0",
    "@rollup/plugin-replace": "^2.3.0",
    "autoprefixer": "^10.2.0",
    "babel-jest": "^26.6.0",
    "clean-css": "^5.1.0",
    "css-loader": "^5.0.0",
    "cssnano": "^4.1.0",
    "eslint": "^7.0.0",
    "frappe-framework": "^13.0.0",
    "jest": "^26.6.0",
    "mini-css-extract-plugin": "^1.3.0",
    "postcss": "^8.2.0",
    "postcss-loader": "^4.1.0",
    "rollup": "^2.0.0",
    "rollup-plugin-terser": "^7.0.0",
    "rollup-plugin-vue": "^6.0.0",
    "style-loader": "^2.0.0",
    "terser": "^5.0.0",
    "vue": "^2.6.0",
    "vue-template-compiler": "^2.6.0",
    "webpack": "^5.0.0",
    "webpack-cli": "^4.0.0"
  },
  "browserslist": [
    "> 1%",
    "last 2 versions",
    "not dead",
    "not ie 11"
  ],
  "engines": {
    "node": ">=12.0.0"
  }
}
EOF

echo "✅ Patched frappe/package.json for Node 12"

# 4. Also patch any app's package.json if they exist
for app in "$BENCH_PATH/apps"/*; do
    if [ -f "$app/package.json" ]; then
        cp "$app/package.json" "$app/package.json.node12.backup"
        # Update engines field
        sed -i 's/"node": ">=14"/"node": ">=12"/g' "$app/package.json"
        sed -i 's/"node": ">=16"/"node": ">=12"/g' "$app/package.json"
        sed -i 's/"node": ">=18"/"node": ">=12"/g' "$app/package.json"
        echo "✅ Patched $(basename $app)/package.json"
    fi
done

# 5. Clean node_modules and reinstall
echo ""
echo "🔧 Reinstalling dependencies..."
cd "$FRAPPE_APP"
rm -rf node_modules yarn.lock package-lock.json
npm install --legacy-peer-deps 2>&1 | tail -20

# 6. Try building
echo ""
echo "🔨 Attempting build..."
cd "$BENCH_PATH"
bench build --app frappe 2>&1 | tail -30

echo ""
echo "=========================================================="
echo "If build succeeded: bench build --app frappe_attendance"
echo "If failed: Check errors above. Common fixes:"
echo "  - npm install -g npm@8  (npm 9+ drops Node 12)"
echo "  - Pin more dependencies in package.json"
echo "  - Consider: nvm install 18 && nvm use 18 (recommended)"