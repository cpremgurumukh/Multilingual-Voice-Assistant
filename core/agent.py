"""
Agentic AI System with Tool Use, Reasoning, and Memory
Advanced LLM integration with multi-step reasoning capabilities.
"""

import json
import re
import requests
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from config import settings
from core.nlu import Intent, NLUResult
from core.conversation import ConversationContext, Message


@dataclass
class Tool:
    """Represents an executable tool"""
    name: str
    description: str
    parameters: Dict[str, Any]
    function: Callable
    category: str = "general"


@dataclass
class ToolResult:
    """Result from tool execution"""
    tool_name: str
    success: bool
    result: Any
    error: Optional[str] = None


class MemoryStore:
    """Persistent memory storage for the agent"""
    
    def __init__(self, storage_path: str = None):
        self.storage_path = Path(storage_path or settings.database.memory_file)
        self.memory: Dict[str, Any] = self._load()
    
    def _load(self) -> Dict:
        """Load memory from storage"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save(self):
        """Save memory to storage"""
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.memory, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving memory: {e}")
    
    def remember(self, key: str, value: Any) -> str:
        """Store a key-value pair"""
        self.memory[key] = {
            "value": value,
            "timestamp": datetime.utcnow().isoformat()
        }
        self._save()
        return f"Remembered {key}"
    
    def recall(self, key: str) -> Optional[Any]:
        """Retrieve a value by key"""
        data = self.memory.get(key)
        if data:
            return data.get("value")
        return None
    
    def forget(self, key: str) -> bool:
        """Remove a key from memory"""
        if key in self.memory:
            del self.memory[key]
            self._save()
            return True
        return False
    
    def list_all(self) -> Dict[str, Any]:
        """List all stored memories"""
        return {k: v["value"] for k, v in self.memory.items()}


class ToolRegistry:
    """Registry of available tools"""
    
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self.memory_store = MemoryStore()
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register default tools"""
        # Time tool
        self.register(Tool(
            name="get_time",
            description="Get current date and time",
            parameters={
                "timezone": {"type": "string", "optional": True}
            },
            function=self._get_time,
            category="utility"
        ))
        
        # Date tool
        self.register(Tool(
            name="get_date",
            description="Get current date",
            parameters={},
            function=self._get_date,
            category="utility"
        ))
        
        # Remember tool
        self.register(Tool(
            name="remember",
            description="Store information in memory",
            parameters={
                "key": {"type": "string", "required": True},
                "value": {"type": "any", "required": True}
            },
            function=self._remember,
            category="memory"
        ))
        
        # Recall tool
        self.register(Tool(
            name="recall",
            description="Retrieve information from memory",
            parameters={
                "key": {"type": "string", "required": True}
            },
            function=self._recall,
            category="memory"
        ))
        
        # Calculator tool
        self.register(Tool(
            name="calculate",
            description="Perform mathematical calculations",
            parameters={
                "expression": {"type": "string", "required": True}
            },
            function=self._calculate,
            category="utility"
        ))
        
        # Search memory tool
        self.register(Tool(
            name="search_memory",
            description="Search through ONLY the user's personal stored memories (things they asked you to remember). Use ONLY when user explicitly asks about their own previously stored information.",
            parameters={
                "query": {"type": "string", "required": True}
            },
            function=self._search_memory,
            category="memory"
        ))
    
    def register(self, tool: Tool):
        """Register a new tool"""
        self.tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """Get tool by name"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[Tool]:
        """List all registered tools"""
        return list(self.tools.values())
    
    def get_tools_description(self) -> str:
        """Get formatted description of all tools"""
        descriptions = []
        for tool in self.tools.values():
            params = ", ".join([
                f"{k}: {v.get('type', 'any')}" 
                for k, v in tool.parameters.items()
            ])
            descriptions.append(
                f"- {tool.name}({params}): {tool.description}"
            )
        return "\n".join(descriptions)
    
    # Tool implementations
    def _get_time(self, args: Dict) -> str:
        """Get current time"""
        now = datetime.now()
        tz = args.get("timezone", "")
        if tz:
            return f"Current time: {now.strftime('%Y-%m-%d %H:%M:%S')} (timezone: {tz})"
        return now.strftime('%Y-%m-%d %H:%M:%S')
    
    def _get_date(self, args: Dict) -> str:
        """Get current date"""
        return datetime.now().strftime('%Y-%m-%d')
    
    def _remember(self, args: Dict) -> str:
        """Remember information"""
        key = args.get("key")
        value = args.get("value")
        if not key or value is None:
            return "Error: Both 'key' and 'value' are required"
        return self.memory_store.remember(key, value)
    
    def _recall(self, args: Dict) -> str:
        """Recall information"""
        key = args.get("key")
        if not key:
            return "Error: 'key' is required"
        value = self.memory_store.recall(key)
        if value is None:
            return f"No memory found for key '{key}'"
        return str(value)
    
    def _calculate(self, args: Dict) -> str:
        """Perform calculation"""
        expression = args.get("expression", "")
        try:
            # Safe evaluation - only allow basic math
            allowed_chars = set("0123456789+-*/(). ")
            if not all(c in allowed_chars for c in expression):
                return "Error: Invalid characters in expression"
            result = eval(expression, {"__builtins__": {}}, {})
            return f"{expression} = {result}"
        except Exception as e:
            return f"Error calculating: {e}"
    
    def _search_memory(self, args: Dict) -> str:
        """Search memory"""
        query = args.get("query", "").lower()
        all_memories = self.memory_store.list_all()
        matches = {
            k: v for k, v in all_memories.items()
            if query in k.lower() or query in str(v).lower()
        }
        if not matches:
            return f"No memories found matching '{query}'"
        return json.dumps(matches, ensure_ascii=False)


class AgenticAI:
    """Agentic AI system with reasoning and tool use"""
    
    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.ollama_base = settings.ollama.base_url.rstrip("/")
        self.default_model = settings.ollama.default_model
    
    def _call_ollama(
        self, 
        model: str, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.7
    ) -> str:
        """Call Ollama API"""
        url = f"{self.ollama_base}/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": False
        }
        
        try:
            response = requests.post(
                url, 
                json=payload, 
                timeout=settings.ollama.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            # Handle different response formats
            if isinstance(data, dict):
                if "message" in data and isinstance(data["message"], dict):
                    return data["message"].get("content", "")
                if "choices" in data:
                    return data["choices"][0]["message"]["content"]
            
            return str(data)
        except Exception as e:
            return f"[Error calling LLM: {e}]"
    
    def _extract_json(self, text: str) -> Optional[Dict]:
        """Extract JSON from text"""
        # Try to find JSON object in text
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if not json_match:
            return None
        
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            # Try with single quotes replaced
            try:
                cleaned = json_match.group(0).replace("'", '"')
                return json.loads(cleaned)
            except Exception:
                return None
    
    def _build_system_prompt(self, language: str, conversation: ConversationContext) -> str:
        """Build system prompt with tools and context"""
        lang_name = self._get_language_name(language)
        tools_desc = self.tool_registry.get_tools_description()
        
        # Add conversation context
        context_info = ""
        if conversation.slots:
            context_info = f"\nCurrent context: {json.dumps(conversation.slots, ensure_ascii=False)}"
        
        # Add extracted entities as hints
        entity_hints = ""
        if conversation.slots:
            entity_hints = f"\n\nIMPORTANT: The user provided the following information:\n{json.dumps(conversation.slots, ensure_ascii=False, indent=2)}"
            
            # Check if this is a recall query
            if "key" in conversation.slots and conversation.current_intent == Intent.RECALL:
                entity_hints += f"\nThe user is asking about their '{conversation.slots['key']}'. Use the 'recall' tool with key='{conversation.slots['key']}'."
            # Check if this is a remember statement
            elif any(k in conversation.slots for k in ["name", "age", "color", "city", "country", "email", "phone"]):
                entity_hints += "\nThis looks like information to remember (key-value pairs). Use the 'remember' tool with these values."
        
        prompt = f"""You are an advanced multilingual AI assistant with tool-use capabilities.

User language: {lang_name} (code: {language})

CRITICAL RULES:
1. ALWAYS respond in the user's language ({lang_name}). Never switch languages.
2. You have access to the following tools:

{tools_desc}

3. When you need to use a tool, respond with ONLY a JSON object (no other text):
   {{"tool": "<tool_name>", "args": {{"param": "value"}}}}

4. If you don't need a tool, respond naturally in the user's language.

5. IMPORTANT - When to use tools vs direct answers:
   - Use 'recall' or 'search_memory' ONLY for the user's personal stored information (things they asked you to remember)
   - For general knowledge questions, creative tasks, explanations, or advice: answer directly WITHOUT tools
   - Examples that should NOT use memory tools: "generate ideas", "tell me about", "explain", "how do I", "what is"

6. For complex tasks, you may use multiple tools in sequence (you'll be called again after each tool use).{context_info}{entity_hints}

Examples:
User: "What time is it?"
Assistant: {{"tool": "get_time", "args": {{}}}}

User: "Remember my favorite color is blue"
Assistant: {{"tool": "remember", "args": {{"key": "favorite_color", "value": "blue"}}}}

User: "my name is John"
Assistant: {{"tool": "remember", "args": {{"key": "name", "value": "John"}}}}

User: "What's 25 * 4?"
Assistant: {{"tool": "calculate", "args": {{"expression": "25 * 4"}}}}

User: "What's my name?"
Assistant: {{"tool": "recall", "args": {{"key": "name"}}}}

User: "generate ideas for writing"
Assistant: Here are some creative writing ideas: 1. A story about time travel... 2. A mystery set in a small town...

User: "tell me about AI"
Assistant: Artificial Intelligence (AI) is...

Now respond to the user's input."""
        
        return prompt
    
    def _get_language_name(self, language: str) -> str:
        """Get language name from code"""
        lang_map = {
            "en": "English",
            "hi": "Hindi",
            "te": "Telugu",
            "ta": "Tamil",
            "es": "Spanish"
        }
        lang_code = language.split("-")[0] if "-" in language else language
        return lang_map.get(lang_code, "English")
    
    def execute_tool(self, tool_name: str, args: Dict) -> ToolResult:
        """Execute a tool"""
        tool = self.tool_registry.get_tool(tool_name)
        if not tool:
            return ToolResult(
                tool_name=tool_name,
                success=False,
                result=None,
                error=f"Tool '{tool_name}' not found"
            )
        
        try:
            result = tool.function(args)
            return ToolResult(
                tool_name=tool_name,
                success=True,
                result=result
            )
        except Exception as e:
            return ToolResult(
                tool_name=tool_name,
                success=False,
                result=None,
                error=str(e)
            )
    
    def process(
        self,
        user_input: str,
        language: str,
        conversation: ConversationContext,
        model: Optional[str] = None,
        max_iterations: int = 3
    ) -> Dict[str, Any]:
        """Process user input with reasoning and tool use"""
        model = model or self.default_model
        system_prompt = self._build_system_prompt(language, conversation)
        
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # Add conversation history for context (last 3 messages, excluding current)
        for msg in conversation.messages[-3:]:
            if msg.content != user_input:  # Don't duplicate current message
                messages.append({
                    "role": msg.role if msg.role in ["user", "assistant"] else "system",
                    "content": msg.content
                })
        
        # Add current user input
        messages.append({"role": "user", "content": user_input})
        
        tool_calls = []
        iterations = 0
        
        while iterations < max_iterations:
            iterations += 1
            
            # Get LLM response
            response = self._call_ollama(model, messages, temperature=0.7)
            
            # Check if response contains tool call
            tool_call = self._extract_json(response)
            
            if tool_call and "tool" in tool_call:
                # Execute tool
                tool_name = tool_call["tool"]
                args = tool_call.get("args", {})
                
                tool_result = self.execute_tool(tool_name, args)
                tool_calls.append({
                    "tool": tool_name,
                    "args": args,
                    "result": tool_result.result,
                    "success": tool_result.success,
                    "error": tool_result.error
                })
                
                # If this was the last iteration, generate response directly
                if iterations >= max_iterations - 1:
                    # Generate a simple confirmation based on tool result
                    if tool_result.success:
                        if tool_name == "remember":
                            key = args.get("key", "information")
                            return {
                                "reply": f"Got it! I've remembered that your {key} is {args.get('value', '')}.",
                                "tool_calls": tool_calls,
                                "iterations": iterations
                            }
                        elif tool_name == "recall":
                            return {
                                "reply": f"{tool_result.result}",
                                "tool_calls": tool_calls,
                                "iterations": iterations
                            }
                        else:
                            return {
                                "reply": f"{tool_result.result}",
                                "tool_calls": tool_calls,
                                "iterations": iterations
                            }
                
                # Add tool call and result to messages
                messages.append({"role": "assistant", "content": json.dumps(tool_call)})
                
                result_text = tool_result.result if tool_result.success else f"Error: {tool_result.error}"
                messages.append({
                    "role": "system", 
                    "content": f"TOOL_RESULT: {result_text}. Now respond to the user naturally in their language."
                })
                
                # Continue to next iteration for final response
                continue
            else:
                # No tool call, this is the final response
                return {
                    "reply": response,
                    "tool_calls": tool_calls,
                    "iterations": iterations
                }
        
        # Max iterations reached - shouldn't happen now
        if tool_calls:
            # If we have tool results, use the last one
            last_tool = tool_calls[-1]
            if last_tool["success"]:
                return {
                    "reply": str(last_tool["result"]),
                    "tool_calls": tool_calls,
                    "iterations": iterations
                }
        
        return {
            "reply": "I've processed your request.",
            "tool_calls": tool_calls,
            "iterations": iterations
        }


# Global agentic AI instance
agentic_ai = AgenticAI()
