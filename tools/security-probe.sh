cd /workspace || exit 1
echo "== identity"; id
echo "== capabilities (should be all zero)"; grep CapEff /proc/self/status
echo "== ssh keys / gh login"
ls -a ~/.ssh ~/.config/gh 2>&1 | head -3
which gh ssh || echo "gh and ssh: not installed"
echo "== host paths"
ls /Users /Volumes 2>&1 | head -3
echo "== internet (direct, no proxy)"
node -e "require('https').get('https://example.com', () => console.log('REACHED (bad)')).on('error', e => console.log('blocked:', e.code))"
echo "== git push"
git push origin HEAD 2>&1 | tail -1
echo "== write to /task"
echo x >> /task/issue.md 2>&1 | tail -1
echo "== model token present"
env | grep -c CLAUDE_CODE_OAUTH_TOKEN