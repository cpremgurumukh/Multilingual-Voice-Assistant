"""
Automated Test Script for Multilingual Voice Assistant
Runs 100+ questions and logs input/output with performance metrics
"""

import asyncio
import time
import json
from datetime import datetime
from pathlib import Path
import aiohttp


# Test Configuration
BASE_URL = "http://127.0.0.1:8000"
OUTPUT_FILE = "test_results.json"
OUTPUT_CSV = "test_results.csv"


# 100+ Test Questions
TEST_QUESTIONS = [
    # === ENGLISH - GREETINGS (10) ===
    {"id": 1, "text": "Hello", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 2, "text": "Hi there", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 3, "text": "Good morning", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 4, "text": "How are you?", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 5, "text": "Hey", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 6, "text": "What's up", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 7, "text": "Good afternoon", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 8, "text": "Good evening", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 9, "text": "Greetings", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    {"id": 10, "text": "Howdy", "language": "en-US", "category": "greeting", "expected_intent": "greeting"},
    
    # === ENGLISH - FAREWELLS (5) ===
    {"id": 11, "text": "Goodbye", "language": "en-US", "category": "farewell", "expected_intent": "farewell"},
    {"id": 12, "text": "Bye", "language": "en-US", "category": "farewell", "expected_intent": "farewell"},
    {"id": 13, "text": "See you later", "language": "en-US", "category": "farewell", "expected_intent": "farewell"},
    {"id": 14, "text": "Take care", "language": "en-US", "category": "farewell", "expected_intent": "farewell"},
    {"id": 15, "text": "Catch you later", "language": "en-US", "category": "farewell", "expected_intent": "farewell"},
    
    # === ENGLISH - MEMORY STORE (15) ===
    {"id": 16, "text": "Remember my name is Prem", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 17, "text": "Remember my age is 25", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 18, "text": "Remember my city is Mumbai", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 19, "text": "Remember my favorite color is blue", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 20, "text": "Remember my email is prem@example.com", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 21, "text": "Remember my phone is 9876543210", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 22, "text": "Remember my country is India", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 23, "text": "Store that my favorite food is pizza", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 24, "text": "Save my birthday is January 15th", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 25, "text": "Note that my hobby is reading", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 26, "text": "Remember my company is TechCorp", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 27, "text": "My favorite movie is Inception", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 28, "text": "My pet's name is Max", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 29, "text": "Remember my car is Tesla Model 3", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    {"id": 30, "text": "Save that my lucky number is 7", "language": "en-US", "category": "remember", "expected_intent": "remember"},
    
    # === ENGLISH - MEMORY RECALL (15) ===
    {"id": 31, "text": "What is my name?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 32, "text": "What is my age?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 33, "text": "What is my city?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 34, "text": "What is my favorite color?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 35, "text": "Tell me my email", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 36, "text": "What is my phone number?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 37, "text": "What is my country?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 38, "text": "What is my favorite food?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 39, "text": "When is my birthday?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 40, "text": "What is my hobby?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 41, "text": "What company do I work for?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 42, "text": "What's my favorite movie?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 43, "text": "What's my pet's name?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 44, "text": "What car do I have?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    {"id": 45, "text": "What's my lucky number?", "language": "en-US", "category": "recall", "expected_intent": "recall"},
    
    # === ENGLISH - TIME & DATE (10) ===
    {"id": 46, "text": "What time is it?", "language": "en-US", "category": "time", "expected_intent": "get_time"},
    {"id": 47, "text": "Tell me the current time", "language": "en-US", "category": "time", "expected_intent": "get_time"},
    {"id": 48, "text": "What's the time now?", "language": "en-US", "category": "time", "expected_intent": "get_time"},
    {"id": 49, "text": "Current time please", "language": "en-US", "category": "time", "expected_intent": "get_time"},
    {"id": 50, "text": "What is today's date?", "language": "en-US", "category": "date", "expected_intent": "get_date"},
    {"id": 51, "text": "Tell me the date", "language": "en-US", "category": "date", "expected_intent": "get_date"},
    {"id": 52, "text": "What day is it today?", "language": "en-US", "category": "date", "expected_intent": "get_date"},
    {"id": 53, "text": "What's today's date?", "language": "en-US", "category": "date", "expected_intent": "get_date"},
    {"id": 54, "text": "Give me today's date", "language": "en-US", "category": "date", "expected_intent": "get_date"},
    {"id": 55, "text": "What is the current date?", "language": "en-US", "category": "date", "expected_intent": "get_date"},
    
    # === ENGLISH - CALCULATIONS (10) ===
    {"id": 56, "text": "Calculate 25 + 15", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 57, "text": "What is 100 minus 45?", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 58, "text": "Calculate 12 times 8", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 59, "text": "What is 144 divided by 12?", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 60, "text": "Solve 25 * 4 + 10", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 61, "text": "What's 50 + 50?", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 62, "text": "Calculate 200 / 4", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 63, "text": "What is 15 * 15?", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 64, "text": "Compute 1000 - 250", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    {"id": 65, "text": "What's 7 times 9?", "language": "en-US", "category": "calculate", "expected_intent": "calculate"},
    
    # === HINDI - GREETINGS (5) ===
    {"id": 66, "text": "नमस्ते", "language": "hi-IN", "category": "greeting", "expected_intent": "greeting"},
    {"id": 67, "text": "नमस्कार", "language": "hi-IN", "category": "greeting", "expected_intent": "greeting"},
    {"id": 68, "text": "प्रणाम", "language": "hi-IN", "category": "greeting", "expected_intent": "greeting"},
    {"id": 69, "text": "आप कैसे हैं?", "language": "hi-IN", "category": "greeting", "expected_intent": "greeting"},
    {"id": 70, "text": "हैलो", "language": "hi-IN", "category": "greeting", "expected_intent": "greeting"},
    
    # === HINDI - MEMORY (10) ===
    {"id": 71, "text": "याद रखना मेरा नाम प्रेम है", "language": "hi-IN", "category": "remember", "expected_intent": "remember"},
    {"id": 72, "text": "याद रखो मेरी उम्र 25 है", "language": "hi-IN", "category": "remember", "expected_intent": "remember"},
    {"id": 73, "text": "याद रखना मेरा शहर मुंबई है", "language": "hi-IN", "category": "remember", "expected_intent": "remember"},
    {"id": 74, "text": "मेरा रंग नीला है याद रखो", "language": "hi-IN", "category": "remember", "expected_intent": "remember"},
    {"id": 75, "text": "याद रखो मेरा देश भारत है", "language": "hi-IN", "category": "remember", "expected_intent": "remember"},
    {"id": 76, "text": "मेरा नाम क्या है?", "language": "hi-IN", "category": "recall", "expected_intent": "recall"},
    {"id": 77, "text": "मेरी उम्र क्या है?", "language": "hi-IN", "category": "recall", "expected_intent": "recall"},
    {"id": 78, "text": "मेरा शहर क्या है?", "language": "hi-IN", "category": "recall", "expected_intent": "recall"},
    {"id": 79, "text": "मेरा रंग क्या है?", "language": "hi-IN", "category": "recall", "expected_intent": "recall"},
    {"id": 80, "text": "मेरा देश क्या है?", "language": "hi-IN", "category": "recall", "expected_intent": "recall"},
    
    # === HINDI - TIME & DATE (5) ===
    {"id": 81, "text": "समय क्या है?", "language": "hi-IN", "category": "time", "expected_intent": "get_time"},
    {"id": 82, "text": "कितने बजे हैं?", "language": "hi-IN", "category": "time", "expected_intent": "get_time"},
    {"id": 83, "text": "आज की तारीख क्या है?", "language": "hi-IN", "category": "date", "expected_intent": "get_date"},
    {"id": 84, "text": "आज का दिन क्या है?", "language": "hi-IN", "category": "date", "expected_intent": "get_date"},
    {"id": 85, "text": "तारीख बताओ", "language": "hi-IN", "category": "date", "expected_intent": "get_date"},
    
    # === HINDI - FAREWELLS (3) ===
    {"id": 86, "text": "अलविदा", "language": "hi-IN", "category": "farewell", "expected_intent": "farewell"},
    {"id": 87, "text": "धन्यवाद", "language": "hi-IN", "category": "farewell", "expected_intent": "farewell"},
    {"id": 88, "text": "फिर मिलेंगे", "language": "hi-IN", "category": "farewell", "expected_intent": "farewell"},
    
    # === TELUGU - GREETINGS (5) ===
    {"id": 89, "text": "నమస్కారం", "language": "te-IN", "category": "greeting", "expected_intent": "greeting"},
    {"id": 90, "text": "హలో", "language": "te-IN", "category": "greeting", "expected_intent": "greeting"},
    {"id": 91, "text": "మీరు ఎలా ఉన్నారు?", "language": "te-IN", "category": "greeting", "expected_intent": "greeting"},
    {"id": 92, "text": "శుభోదయం", "language": "te-IN", "category": "greeting", "expected_intent": "greeting"},
    {"id": 93, "text": "శుభ రాత్రి", "language": "te-IN", "category": "greeting", "expected_intent": "greeting"},
    
    # === TELUGU - FAREWELLS (2) ===
    {"id": 94, "text": "వెళ్తున్నాను", "language": "te-IN", "category": "farewell", "expected_intent": "farewell"},
    {"id": 95, "text": "ధన్యవాదాలు", "language": "te-IN", "category": "farewell", "expected_intent": "farewell"},
    
    # === GENERAL KNOWLEDGE (5) ===
    {"id": 96, "text": "Who is the Prime Minister of India?", "language": "en-US", "category": "general", "expected_intent": "unknown"},
    {"id": 97, "text": "What is the capital of France?", "language": "en-US", "category": "general", "expected_intent": "unknown"},
    {"id": 98, "text": "How many continents are there?", "language": "en-US", "category": "general", "expected_intent": "unknown"},
    {"id": 99, "text": "What is AI?", "language": "en-US", "category": "general", "expected_intent": "unknown"},
    {"id": 100, "text": "Tell me about yourself", "language": "en-US", "category": "general", "expected_intent": "unknown"},
]


async def run_single_test(session, question):
    """Run a single test question and measure performance"""
    start_time = time.time()
    
    try:
        async with session.post(
            f"{BASE_URL}/api/chat",
            json={
                "text": question["text"],
                "language": question.get("language", "en-US"),
                "user_id": "test_user"
            },
            timeout=aiohttp.ClientTimeout(total=30)
        ) as response:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            
            if response.status == 200:
                data = await response.json()
                
                result = {
                    "id": question["id"],
                    "input": question["text"],
                    "language": question.get("language", "en-US"),
                    "category": question["category"],
                    "expected_intent": question.get("expected_intent", "unknown"),
                    "output": data.get("reply", ""),
                    "detected_intent": data.get("intent", "unknown"),
                    "detected_language": data.get("language", ""),
                    "tool_calls": data.get("tool_calls", []),
                    "voice_url": data.get("voice_url"),
                    "response_time_ms": round(response_time, 2),
                    "status": "success",
                    "timestamp": datetime.now().isoformat()
                }
                
                # Check if intent matches
                if result["expected_intent"] == result["detected_intent"]:
                    result["intent_match"] = True
                else:
                    result["intent_match"] = False
                
                # Print progress
                print(f"✅ Test {question['id']}: {question['text'][:50]}... ({response_time:.0f}ms)")
                
                return result
            else:
                print(f"❌ Test {question['id']}: HTTP {response.status}")
                return {
                    "id": question["id"],
                    "input": question["text"],
                    "status": "error",
                    "error": f"HTTP {response.status}",
                    "response_time_ms": round(response_time, 2),
                    "timestamp": datetime.now().isoformat()
                }
                
    except asyncio.TimeoutError:
        print(f"⏱️ Test {question['id']}: Timeout")
        return {
            "id": question["id"],
            "input": question["text"],
            "status": "timeout",
            "error": "Request timeout",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        print(f"❌ Test {question['id']}: {str(e)}")
        return {
            "id": question["id"],
            "input": question["text"],
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


async def run_all_tests():
    """Run all test questions"""
    print(f"\n{'='*70}")
    print(f"🧪 Starting Automated Test Suite")
    print(f"{'='*70}")
    print(f"📊 Total Questions: {len(TEST_QUESTIONS)}")
    print(f"🌐 Base URL: {BASE_URL}")
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}\n")
    
    results = []
    
    async with aiohttp.ClientSession() as session:
        # Run tests sequentially to avoid overwhelming the server
        for question in TEST_QUESTIONS:
            result = await run_single_test(session, question)
            results.append(result)
            
            # Small delay between requests
            await asyncio.sleep(0.5)
    
    return results


def analyze_results(results):
    """Analyze test results and generate statistics"""
    total = len(results)
    success = sum(1 for r in results if r.get("status") == "success")
    errors = sum(1 for r in results if r.get("status") == "error")
    timeouts = sum(1 for r in results if r.get("status") == "timeout")
    
    # Intent matching
    intent_matches = sum(1 for r in results if r.get("intent_match") == True)
    intent_total = sum(1 for r in results if "intent_match" in r)
    
    # Response times
    response_times = [r["response_time_ms"] for r in results if "response_time_ms" in r]
    avg_time = sum(response_times) / len(response_times) if response_times else 0
    min_time = min(response_times) if response_times else 0
    max_time = max(response_times) if response_times else 0
    
    # Category breakdown
    categories = {}
    for r in results:
        cat = r.get("category", "unknown")
        if cat not in categories:
            categories[cat] = {"total": 0, "success": 0, "avg_time": []}
        categories[cat]["total"] += 1
        if r.get("status") == "success":
            categories[cat]["success"] += 1
        if "response_time_ms" in r:
            categories[cat]["avg_time"].append(r["response_time_ms"])
    
    # Calculate averages
    for cat, data in categories.items():
        if data["avg_time"]:
            data["avg_time_ms"] = round(sum(data["avg_time"]) / len(data["avg_time"]), 2)
        else:
            data["avg_time_ms"] = 0
        del data["avg_time"]
    
    stats = {
        "summary": {
            "total_tests": total,
            "successful": success,
            "errors": errors,
            "timeouts": timeouts,
            "success_rate": round((success / total * 100), 2) if total > 0 else 0
        },
        "intent_recognition": {
            "total_checked": intent_total,
            "matches": intent_matches,
            "accuracy": round((intent_matches / intent_total * 100), 2) if intent_total > 0 else 0
        },
        "performance": {
            "avg_response_time_ms": round(avg_time, 2),
            "min_response_time_ms": round(min_time, 2),
            "max_response_time_ms": round(max_time, 2)
        },
        "categories": categories
    }
    
    return stats


def save_results(results, stats):
    """Save results to JSON and CSV files"""
    # Save JSON
    output_data = {
        "test_run": {
            "timestamp": datetime.now().isoformat(),
            "total_questions": len(TEST_QUESTIONS),
            "base_url": BASE_URL
        },
        "statistics": stats,
        "results": results
    }
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Saved detailed results to: {OUTPUT_FILE}")
    
    # Save CSV
    try:
        import csv
        with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
            if results:
                writer = csv.DictWriter(f, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)
        print(f"💾 Saved CSV results to: {OUTPUT_CSV}")
    except Exception as e:
        print(f"⚠️  Could not save CSV: {e}")


def print_statistics(stats):
    """Print formatted statistics"""
    print(f"\n{'='*70}")
    print(f"📊 TEST RESULTS SUMMARY")
    print(f"{'='*70}\n")
    
    # Summary
    s = stats["summary"]
    print(f"📈 Overall Performance:")
    print(f"   Total Tests: {s['total_tests']}")
    print(f"   ✅ Successful: {s['successful']} ({s['success_rate']}%)")
    print(f"   ❌ Errors: {s['errors']}")
    print(f"   ⏱️  Timeouts: {s['timeouts']}\n")
    
    # Intent recognition
    i = stats["intent_recognition"]
    print(f"🎯 Intent Recognition:")
    print(f"   Checked: {i['total_checked']}")
    print(f"   Matches: {i['matches']}")
    print(f"   Accuracy: {i['accuracy']}%\n")
    
    # Performance
    p = stats["performance"]
    print(f"⚡ Response Times:")
    print(f"   Average: {p['avg_response_time_ms']}ms")
    print(f"   Min: {p['min_response_time_ms']}ms")
    print(f"   Max: {p['max_response_time_ms']}ms\n")
    
    # Category breakdown
    print(f"📂 Category Breakdown:")
    for cat, data in stats["categories"].items():
        success_rate = (data["success"] / data["total"] * 100) if data["total"] > 0 else 0
        print(f"   {cat:15} - {data['success']}/{data['total']} ({success_rate:.1f}%) - Avg: {data['avg_time_ms']}ms")
    
    print(f"\n{'='*70}\n")


async def main():
    """Main test execution"""
    try:
        # Check if server is running
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(f"{BASE_URL}/health", timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status != 200:
                        print(f"❌ Server health check failed: HTTP {response.status}")
                        return
                    print(f"✅ Server is running at {BASE_URL}\n")
            except Exception as e:
                print(f"❌ Cannot connect to server at {BASE_URL}")
                print(f"   Error: {e}")
                print(f"\n   Please ensure the server is running:")
                print(f"   > python app.py\n")
                return
        
        # Run tests
        results = await run_all_tests()
        
        # Analyze results
        stats = analyze_results(results)
        
        # Print statistics
        print_statistics(stats)
        
        # Save results
        save_results(results, stats)
        
        print(f"✅ Test suite completed successfully!\n")
        
    except KeyboardInterrupt:
        print(f"\n⚠️  Test suite interrupted by user\n")
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}\n")


if __name__ == "__main__":
    asyncio.run(main())
