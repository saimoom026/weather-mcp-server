# Weather MCP Server - Quick Start Guide

## 🚀 5-Minute Deployment

### Step 1: Deploy the MCP Server

**Option A: Using Databricks CLI**
```bash
cd /Workspace/Users/<your-email>/weather-mcp-server
databricks apps create weather-mcp-server \
  --source-code-path .
```

**Option B: Using Databricks UI**
1. Navigate to **Apps** in Databricks workspace
2. Click **Create App**
3. **Source**: `/Workspace/Users/<your-email>/weather-mcp-server`
4. **Name**: `weather-mcp-server`
5. Click **Deploy**

**Wait for deployment** (~2-3 minutes)  
✅ App URL: `https://<workspace-url>/apps/weather-mcp-server`

---

### Step 2: Register MCP Server in Agent Bricks

1. Go to **Agents** → **External Tools**
2. Click **Add External MCP Server**
3. Fill in:
   - **Name**: `weather-prediction`
   - **URL**: `https://<workspace-url>/apps/weather-mcp-server/mcp/sse`
   - **Description**: `Weather forecast and prediction tools`
4. Click **Save**

✅ Agent Bricks will auto-discover all 4 tools

---

### Step 3: Create the Weather Assistant Agent

1. Go to **Agents** → **Create Agent**
2. **Name**: `Weather Assistant`
3. **System Prompt**: Copy-paste from `agent_config.md` (lines 7-199)
4. **External Tools**: Select `weather-prediction`
5. **Model**: GPT-4, Claude 3.5 Sonnet, or GPT-4 Turbo
6. Click **Save** and **Activate**

---

### Step 4: Test It!

Try these queries in the agent chat:

```
🌧️  "Will it rain in Chicago tomorrow?"
🌡️  "What's the weather like in Austin this weekend?"
🧥  "Should I bring a jacket to Seattle next week?"
🌍  "Is it a good day to travel to Paris on August 15th?"
📍  "What's the current weather in Miami?"
```

**Expected behavior:**
- Agent calls the appropriate weather tool
- Interprets the result
- Provides a clear, actionable answer
- No hallucination (all data comes from tools)

---

## 🛠️ Troubleshooting

### App won't start
- Check `requirements.txt` is present
- Verify `app.yaml` command points to `weather_mcp_server.py`
- Check app logs: `databricks apps logs weather-mcp-server`

### Agent can't find MCP server
- Verify MCP URL ends with `/mcp/sse` (not just the app URL)
- Check app is running: visit app URL directly
- Refresh external tools list in Agent Bricks

### Agent gives wrong answers
- Check tool calls in agent debug panel
- Verify system prompt was copied correctly
- Make sure agent model is GPT-4 or equivalent (not GPT-3.5)

### Location not found errors
- Try more specific location: "Seattle, WA" not just "Seattle"
- Use major cities for testing
- Check geocoding works: test `weather_broker.get_current_weather("Chicago")`

---

## 📚 Documentation Files

| File | Purpose |
|------|----------|
| `README.md` | Full documentation (architecture, tools, setup) |
| `SUBMISSION_SUMMARY.md` | Assignment checklist and deliverables |
| `DEMO_EXAMPLES.md` | 6 detailed agent Q&A demonstrations |
| `agent_config.md` | Complete agent system prompt |
| `QUICK_START.md` | This file (5-minute deployment) |
| `test_weather.py` | Test script for weather broker |

---

## 🔧 Local Testing (Optional)

Before deploying, you can test the weather broker locally:

```bash
cd /Workspace/Users/<your-email>/weather-mcp-server
python test_weather.py
```

Expected output:
```
✅ TEST 1: get_current_weather('Chicago') - PASSED
✅ TEST 2: get_forecast('Austin', days=3) - PASSED
✅ TEST 3: predict_umbrella_needed('Seattle', tomorrow) - PASSED
✅ TEST 4: get_current_weather('InvalidCityXYZ123') - PASSED (error handled)
```

---

## ✅ Success Criteria

Your deployment is successful when:

1. ✅ App is running at `https://<workspace-url>/apps/weather-mcp-server`
2. ✅ MCP server registered in Agent Bricks external tools
3. ✅ Agent can discover 4 tools (check agent debug panel)
4. ✅ Test queries return correct answers (not "I don't have access...")
5. ✅ Agent calls tools before answering (check tool call logs)
6. ✅ Bad locations return clean errors (not stack traces)

---

## 🎯 Example Success Test

**Query:** "Will it rain in Chicago tomorrow?"

**Expected agent response:**
```
No rain expected in Chicago tomorrow (August 9th). 

There's only a 15% chance of precipitation with no significant 
rainfall forecasted. You won't need an umbrella.

Expect partly cloudy skies with highs around 78°F and lows 
around 63°F.
```

**Check the agent debug panel:**
- Tool called: `predict_umbrella_needed`
- Parameters: `{"location": "Chicago", "date": "2026-08-09"}`
- Result: Valid JSON with `recommendation`, `confidence`, `reasoning`

**What success looks like:**
- ✅ Tool was called (not skipped)
- ✅ Date was converted to ISO format (not "tomorrow")
- ✅ Answer references tool output (precip %, reasoning)
- ✅ Clear yes/no answer upfront
- ✅ No "I don't have access" or "based on my knowledge"

---

## 🆘 Need Help?

Check these files:
1. `README.md` - Detailed setup instructions
2. `DEMO_EXAMPLES.md` - Expected agent behavior examples
3. `agent_config.md` - Copy system prompt from here
4. `SUBMISSION_SUMMARY.md` - Requirements checklist

Or test components individually:
- Weather broker: `python test_weather.py`
- MCP server: Visit app URL in browser (should see JSON)
- Agent tools: Check Agent Bricks external tools panel

---

**Ready to deploy! 🚀**
