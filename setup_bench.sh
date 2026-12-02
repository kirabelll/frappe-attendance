#!/bin/bash
# Frappe Attendance - Bench Setup Script
# Ensures Node.js 18+ is used (required by Frappe v14+)

set -e

echo "🔧 Setting up Frappe Attendance bench..."

# Check Node version
REQUIRED_NODE="18"
CURRENT_NODE=$(node --version | sed 's/v//' | cut -d. -f1)

if [ "$CURRENT_NODE" -lt "$REQUIRED_NODE" ]; then
    echo "❌ Node.js $CURRENT_NODE detected. Frappe requires Node.js >= $REQUIRED_NODE"
    echo ""
    echo "🔧 Installing Node.js $REQUIRED_NODE via nvm..."

    # Install nvm if missing
    if ! command -v nvm &> /dev/null; then
        curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
        export NVM_DIR="$HOME/.nvm"
        [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
    fi

    # Install and use Node 18
    nvm install $REQUIRED_NODE
    nvm use $REQUIRED_NODE
    nvm alias default $REQUIRED_NODE

    echo "✅ Node.js $(node --version) now active"
else
    echo "✅ Node.js $(node --version) meets requirement (>= $REQUIRED_NODE)"
fi

# Verify yarn
if ! command -v yarn &> /dev/null; then
    echo "📦 Installing yarn..."
    npm install -g yarn
fi

echo "✅ Bench environment ready"
echo ""
echo "Next steps:"
echo "  cd /path/to/frappe-bench"
echo "  bench get-app https://github.com/your-org/frappe-attendance"
echo "  bench --site your-site install-app frappe_attendance"