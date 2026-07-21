# Stop hook: record work progress to workrecord/
# Receives session context as JSON via stdin (when available)
# Falls back to timestamp-only recording

$workrecordDir = Join-Path $PSScriptRoot "../../workrecord"

# Ensure workrecord directory exists
if (-not (Test-Path $workrecordDir)) {
    New-Item -ItemType Directory -Path $workrecordDir -Force | Out-Null
}

$today = Get-Date -Format "yyyy-MM-dd"

# Find the next sequence number for today
$existingFiles = Get-ChildItem -Path $workrecordDir -Filter "$today-*.md" -ErrorAction SilentlyContinue
$seq = 1
if ($existingFiles) {
    $maxSeq = 0
    foreach ($f in $existingFiles) {
        if ($f.Name -match "$today-(\d+)\.md$") {
            $n = [int]$Matches[1]
            if ($n -gt $maxSeq) { $maxSeq = $n }
        }
    }
    $seq = $maxSeq + 1
}

$filename = "$today-{0:D2}.md" -f $seq
$filepath = Join-Path $workrecordDir $filename

# Try to read stdin (JSON context from Claude Code)
$sessionInfo = ""
try {
    $rawInput = $input | Out-String
    if ($rawInput.Trim()) {
        $sessionData = $rawInput | ConvertFrom-Json
        $sessionInfo = @"

## Session Context
- **Model**: $($sessionData.model)
- **Messages**: $($sessionData.message_count)
- **Git branch**: $($sessionData.git_branch)
"@
    }
} catch {
    # No stdin or invalid JSON — proceed without session context
}

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

$content = @"
# Work Record - $today (#$seq)

**Time**: $timestamp
$sessionInfo

## Summary
<!-- Brief summary of work done in this session -->

## Changes
<!-- List files changed, decisions made, issues resolved -->

## Next Steps
<!-- What should be done next -->
"@

Set-Content -Path $filepath -Value $content -Encoding UTF8

Write-Output "Work record saved: $filepath"
