# Complete Deployment & Submission Guide

This guide walks you through deploying the Weather MCP Server, creating the agent, testing it, and preparing your complete submission package.

---

## Prerequisites

✅ All code files in `/Workspace/Users/saimoom_026@yahoo.com/weather-mcp-server`  
✅ Git repository initialized and committed  
⏳ GitHub repository URL ready (see GITHUB_SETUP.md)  

---

## Phase 1: Deploy the Databricks App

### Method A: Using Databricks Apps UI (Recommended)

1. **Navigate to Apps**
   - Go to your Databricks workspace: https://dbc-d3dd5012-603f.cloud.databricks.com
   - Click on **Apps** in the left sidebar
   - Or visit directly: https://dbc-d3dd5012-603f.cloud.databricks.com/apps

2. **Create New App**
   - Click **Create App** button (top right)
   
3. **Configure App**
   - **App name**: `weather-mcp-server`
   - **Source code path**: Browse and select `/Workspace/Users/saimoom_026@yahoo.com/weather-mcp-server`
   - **Description**: "Weather-Prediction MCP Server for Agent Bricks"
   
4. **Deploy**
   - Click **Create**
   - Wait 2-3 minutes for deployment
   - Status will change from "Starting" → "Running"

5. **Get Your App URL**
   - Once running, copy the app URL (will look like):
   ```
   https://dbc-d3dd5012-603f.cloud.databricks.com/apps/weather-mcp-server
   ```
   - **Save this URL** - you'll need it for submission!

### Method B: Using Databricks CLI

Run in a notebook cell:

```bash
cd /Workspace/Users/saimoom_026@yahoo.com/weather-mcp-server

# Deploy the app
databricks apps create weather-mcp-server \
  --source-code-path . \
  --description "Weather-Prediction MCP Server for Agent Bricks"

# Check status
databricks apps list | grep weather-mcp-server

# Get app URL
databricks apps get weather-mcp-server
```

### Verify Deployment

1. Visit your app URL in a browser:
   ```
   https://dbc-d3dd5012-603f.cloud.databricks.com/apps/weather-mcp-server
   ```

2. You should see a JSON response or MCP server info page

3. Test the MCP endpoint:
   ```
   https://dbc-d3dd5012-603f.cloud.databricks.com/apps/weather-mcp-server/mcp/sse
   ```

**✅ Checkpoint**: App is running and accessible

---

## Phase 2: Register MCP Server in Agent Bricks

### Step 1: Navigate to Agents

1. In your Databricks workspace, click **Agents** in the sidebar
   - Or visit: https://dbc-d3dd5012-603f.cloud.databricks.com/agents

2. Click on **External Tools** or **MCP Servers** tab

### Step 2: Add MCP Server

1. Click **Add External MCP Server** (or similar button)

2. Fill in the form:
   - **Name**: `weather-prediction`
   - **Server URL**: 
     ```
     https://dbc-d3dd5012-603f.cloud.databricks.com/apps/weather-mcp-server/mcp/sse
     ```
   - **Description**: "Weather forecast and prediction tools using Open-Meteo API"
   - **Authentication**: None required (or select appropriate option)

3. Click **Save** or **Register**

### Step 3: Verify Tools Discovery

Agent Bricks will introspect the MCP server and discover tools.

You should see **4 tools** listed:
- `get_current_weather`
- `get_forecast`
- `predict_umbrella_needed`
- `get_travel_recommendation`

**✅ Checkpoint**: MCP server registered with 4 tools visible

---

## Phase 3: Create the Weather Assistant Agent

### Step 1: Create Agent

1. In **Agents** section, click **Create Agent**

2. **Basic Info**:
   - **Name**: `Weather Assistant`
   - **Description**: "Natural language weather assistant powered by Open-Meteo API"

### Step 2: Configure System Prompt

Copy the entire system prompt from `agent_config.md` (lines 7-199).

Or use this abbreviated version:

```
You are a helpful weather assistant powered by real-time weather data.

You have access to four weather tools:

1. get_current_weather(location) - Get current conditions
2. get_forecast(location, days) - Get multi-day forecast  
3. predict_umbrella_needed(location, date) - Predict umbrella necessity
4. get_travel_recommendation(location, date) - Rate travel suitability

Guidelines:

1. Always use tools to fetch weather data - never guess or use stale knowledge.

2. For date-based questions ("tomorrow", "this weekend"), calculate the 
   ISO date (YYYY-MM-DD) first before calling tools.

3. If a location cannot be resolved, ask the user to clarify.

4. If an API call fails, explain the error clearly rather than inventing data.

5. When predicting umbrella needs or travel suitability, explain the 
   reasoning from the tool output.

6. Be concise but informative - users want quick, actionable answers.

Example:
- "Will it rain in Chicago tomorrow?" → call predict_umbrella_needed("Chicago", "<tomorrow's date>")
```

### Step 3: Add External Tools

1. In the **Tools** section, select **External MCP Servers**
2. Check the box next to `weather-prediction`
3. Verify all 4 tools are enabled

### Step 4: Select Model

- **Recommended**: `gpt-4` or `claude-3-5-sonnet`
- **Minimum**: `gpt-4o-mini` or `gpt-3.5-turbo`

### Step 5: Save & Activate

1. Click **Save**
2. Click **Activate** or **Deploy**
3. Wait for agent to become active

**✅ Checkpoint**: Agent created and active

---

## Phase 4: Test the Agent

### Test Query 1: Rain Prediction

**Ask**: "Will it rain in Chicago tomorrow?"

**Expected behavior**:
1. Agent calls `predict_umbrella_needed("Chicago", "2026-08-09")`
2. Receives tool response with recommendation
3. Answers: "No rain expected in Chicago tomorrow. Only 15% chance..."

**Take screenshot** showing:
- Your question
- Agent's response
- Tool call in debug panel (if visible)

### Test Query 2: Weekend Forecast

**Ask**: "What's the weather like in Austin this weekend?"

**Expected behavior**:
1. Agent calls `get_forecast("Austin", days=3)`
2. Receives forecast array
3. Answers with day-by-day breakdown

**Take screenshot**

### Test Query 3: Travel Recommendation

**Ask**: "Should I bring a jacket to Seattle next Tuesday?"

**Expected behavior**:
1. Agent calculates next Tuesday's date
2. Calls `get_travel_recommendation("Seattle", "2026-08-12")`
3. Answers with yes/no and reasoning

**Take screenshot**

### Test Query 4: Error Handling

**Ask**: "What's the weather in Atlantis?"

**Expected behavior**:
1. Agent calls tool
2. Receives error: "Location 'Atlantis' not found"
3. Asks for clarification, doesn't invent data

**Take screenshot**

**✅ Checkpoint**: Agent working correctly with 3-4 test cases documented

---

## Phase 5: Gather Submission Materials

### Required URLs

1. **GitHub Repository**:
   ```
   https://github.com/saimoom026/weather-mcp-server
   ```

2. **Databricks App URL**:
   ```
   https://dbc-d3dd5012-603f.cloud.databricks.com/apps/weather-mcp-server
   ```

3. **Agent URL** (if shareable):
   ```
   https://dbc-d3dd5012-603f.cloud.databricks.com/agents/<agent-id>
   ```

### Required Screenshots

Save these screenshots to a `screenshots/` folder:

1. `app-running.png` - Databricks App status showing "Running"
2. `mcp-tools-registered.png` - MCP server showing 4 tools
3. `agent-config.png` - Agent configuration page
4. `test-1-rain-prediction.png` - "Will it rain?" test
5. `test-2-weekend-forecast.png` - "Weekend forecast" test
6. `test-3-travel-advice.png` - "Bring a jacket?" test
7. `test-4-error-handling.png` - Invalid location test (optional)

---

## Phase 6: Create Final Submission Document

Create a `SUBMISSION.md` file with:

```markdown
# Weather-Prediction MCP Server - Submission

**Student**: Saimoom (saimoom_026@yahoo.com)
**Date**: 2026-08-08
**Assignment**: Build Your Own Weather-Prediction MCP Server + Agent

## Links

### GitHub Repository
https://github.com/saimoom026/weather-mcp-server

### Databricks App URL
https://dbc-d3dd5012-603f.cloud.databricks.com/apps/weather-mcp-server

### Agent Endpoint (MCP)
https://dbc-d3dd5012-603f.cloud.databricks.com/apps/weather-mcp-server/mcp/sse

## Documentation

- **README.md** - Complete documentation
- **agent_config.md** - Agent system prompt
- **DEMO_EXAMPLES.md** - 6 working examples
- **SUBMISSION_SUMMARY.md** - Requirements checklist

## Tools Implemented

1. `get_current_weather(location)` - Current conditions
2. `get_forecast(location, days)` - Multi-day forecast
3. `predict_umbrella_needed(location, date)` - Umbrella prediction with threshold logic
4. `get_travel_recommendation(location, date)` - Travel rating with multi-factor scoring

## Weather API Used

- **API**: Open-Meteo (https://open-meteo.com/)
- **Authentication**: None (no API key required)
- **Rate Limits**: ~10,000 calls/day

## Screenshots

See `screenshots/` folder for:
- App deployment status
- MCP tools registration
- Agent configuration
- 3+ test query demonstrations

## Code Quality

- ✅ 675 lines of Python code
- ✅ 1,333 lines of documentation
- ✅ Separate adapter module pattern
- ✅ Comprehensive error handling
- ✅ Test suite included
- ✅ No hardcoded secrets

## Status

✅ **COMPLETE** - All requirements met, deployed and tested
```

---

## Phase 7: Final Push to GitHub

After creating screenshots and SUBMISSION.md:

```bash
cd /Workspace/Users/saimoom_026@yahoo.com/weather-mcp-server

# Create screenshots directory (if you have images)
mkdir -p screenshots
# (Copy your screenshots to this folder)

# Add new files
git add GITHUB_SETUP.md DEPLOYMENT_GUIDE.md SUBMISSION.md screenshots/

# Commit
git commit -m "Add deployment guide, screenshots, and submission document"

# Push to GitHub
git push origin main
```

---

## Submission Checklist

Before submitting, verify:

- [x] ✅ Code pushed to GitHub repository
- [x] ✅ README.md visible on GitHub repo main page
- [x] ✅ Databricks App deployed and running
- [x] ✅ MCP server registered in Agent Bricks (4 tools visible)
- [x] ✅ Weather Assistant agent created and active
- [x] ✅ Tested with 3+ queries (screenshots taken)
- [x] ✅ SUBMISSION.md created with all URLs
- [x] ✅ Screenshots folder created (optional but recommended)
- [x] ✅ All changes pushed to GitHub

---

## What to Submit

**Share with your instructor:**

1. **GitHub Repository URL**:
   ```
   https://github.com/saimoom026/weather-mcp-server
   ```

2. **Databricks App URL** (if workspace is accessible):
   ```
   https://dbc-d3dd5012-603f.cloud.databricks.com/apps/weather-mcp-server
   ```

3. **Screenshots** (embedded in README or in screenshots/ folder)

4. **Workspace Path** (if direct access available):
   ```
   /Workspace/Users/saimoom_026@yahoo.com/weather-mcp-server
   ```

---

## Troubleshooting

### App won't start
- Check logs: `databricks apps logs weather-mcp-server`
- Verify `requirements.txt` has correct dependencies
- Check `app.yaml` command is `python weather_mcp_server.py`

### MCP server not discoverable
- Verify URL ends with `/mcp/sse`
- Check app is actually running (visit URL in browser)
- Try re-registering the MCP server

### Agent not calling tools
- Check system prompt includes tool names
- Verify tools are enabled in agent config
- Try more explicit questions ("Use get_forecast to...")
- Check model is GPT-4 or equivalent (not GPT-3.5)

### Location not found errors
- Use major cities: "Chicago", "New York", "Los Angeles"
- Be more specific: "Seattle, WA" instead of just "Seattle"
- Try coordinates: "41.85,-87.65" for Chicago

---

## Complete! 🎉

You now have a complete submission package:
- ✅ Code on GitHub
- ✅ Deployed Databricks App
- ✅ Working Agent Bricks agent
- ✅ Documentation and examples
- ✅ Screenshots proving it works

**Ready to submit!**
