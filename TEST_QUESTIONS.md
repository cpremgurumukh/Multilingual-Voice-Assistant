# 50 Test Questions for Multilingual Voice Assistant

## English Questions (Greetings & Basic)
1. Hello
2. Hi there
3. Good morning
4. How are you?
5. Hey assistant
6. Goodbye
7. See you later
8. Bye

## Memory - Remember (English)
9. Remember my name is Prem
10. Remember my favorite color is blue
11. Remember my age is 25
12. Remember my city is Mumbai
13. Remember my phone number is 9876543210
14. Remember my email is prem@example.com
15. Remember my birthday is January 15th
16. Remember my favorite food is pizza

## Memory - Recall (English)
17. What is my name?
18. What is my favorite color?
19. What is my age?
20. What is my city?
21. Tell me my phone number
22. What is my email?
23. What is my birthday?
24. What is my favorite food?

## Time & Date (English)
25. What time is it?
26. Tell me the current time
27. What's the time now?
28. What is today's date?
29. Tell me the date
30. What day is it today?

## Calculations (English)
31. Calculate 25 + 15
32. What is 100 minus 45?
33. Calculate 12 times 8
34. What is 144 divided by 12?
35. Solve 25 * 4 + 10

## Hindi Questions (हिन्दी)
36. नमस्ते
37. आप कैसे हैं?
38. याद रखना मेरा नाम प्रेम है
39. याद रखो मेरा शहर दिल्ली है
40. मेरा नाम क्या है?
41. मेरा शहर क्या है?
42. समय क्या है?
43. आज की तारीख क्या है?
44. अलविदा
45. धन्यवाद

## Telugu Questions (తెలుగు)
46. నమస్కారం
47. మీ పేరు ఏమిటి?
48. ధన్యవాదాలు
49. వెళ్తున్నాను
50. మీరు ఎలా ఉన్నారు?

---

## Additional Complex Questions (Bonus)

### General Knowledge
- Who is the Prime Minister of India?
- What is the capital of France?
- How many continents are there?
- What is the speed of light?
- When did India gain independence?

### Conversational
- Tell me a joke
- What can you do?
- How does your memory work?
- What languages do you support?
- Can you help me with calculations?

### Memory Search
- Search my notes for email
- Find all information about my birthday
- Show me everything you remember about me

### Mixed Language (Hinglish)
- Hello, mera naam Prem hai
- What time है अभी?
- Remember my favorite color है red
- Mera city क्या है?

### Voice & TTS Testing
- Speak this in Hindi: आपका स्वागत है
- Say hello in Telugu
- Pronounce this: Multilingual Voice Assistant
- Test voice synthesis

### Edge Cases
- (Empty message)
- ??????
- 123456789
- @#$%^&*()
- Very long message with lots and lots and lots of words to test how the assistant handles lengthy input

### Tool Integration
- Remember multiple things: my name is Prem, my age is 25, and I live in Mumbai
- Calculate 15 + 20 and remember the result as my lucky number
- What's the time and date right now?
- Search for all my saved information

### Error Handling
- What is my favorite movie? (not saved)
- Calculate abc + xyz (invalid)
- Remember (incomplete command)
- Recall xyz (non-existent key)

---

## Testing Strategy

### Fast Response Testing (Should be <100ms)
- All greetings (Hello, Hi, नमस्ते, etc.)
- Farewells (Goodbye, Bye, अलविदा, etc.)
- Time queries
- Date queries
- Simple recall (What is my name?)

### LLM Response Testing (2-4 seconds)
- General knowledge questions
- Complex conversations
- Joke requests
- Open-ended queries

### Memory Testing
1. Store: "Remember my name is Prem"
2. Recall: "What is my name?" → Should return "Prem"
3. Store Hindi: "याद रखना मेरा शहर दिल्ली है"
4. Recall Hindi: "मेरा शहर क्या है?" → Should return "दिल्ली"
5. Cross-language: Store in English, recall in Hindi (or vice versa)

### Multilingual Testing
- Switch languages mid-conversation
- Test script detection (Devanagari, Telugu, Tamil)
- Test voice synthesis for each language
- Verify proper Unicode handling

### Voice Testing
- Send voice notes (Telegram)
- Check TTS quality for each language
- Verify MP3 file generation
- Test voice playback

---

## Expected Response Times

| Query Type | Expected Time | Example |
|------------|---------------|---------|
| Greeting | <50ms | "Hello" → "Hello! How can I help you today?" |
| Time/Date | <50ms | "What time is it?" → "The current time is 5:30 PM" |
| Simple Recall | <100ms | "What is my name?" → "Prem" |
| Calculation | <100ms | "Calculate 25 + 15" → "40" |
| General Query | 2-4s | "Who is the PM of India?" → LLM response |
| Complex Task | 3-5s | Tool use + LLM reasoning |

---

## Success Criteria

✅ Language auto-detection works correctly
✅ Memory stores and recalls accurately
✅ Fast responses are <100ms
✅ Voice synthesis works for all languages
✅ Telegram bot responds to all queries
✅ Web interface displays responses correctly
✅ No crashes or errors
✅ Proper Unicode rendering

---

## Testing Checklist

### Web Interface
- [ ] Open http://127.0.0.1:8000
- [ ] Page loads without errors
- [ ] Language selector works
- [ ] Send text message
- [ ] Receive text response
- [ ] Voice playback works
- [ ] Conversation history displays
- [ ] Model selector changes model

### Telegram Bot
- [ ] Send text message
- [ ] Receive text response
- [ ] Send voice note
- [ ] Receive voice reply
- [ ] All languages work
- [ ] Tools work (remember/recall)
- [ ] Fast responses are instant

### Memory System
- [ ] Store data in English
- [ ] Recall data in English
- [ ] Store data in Hindi
- [ ] Recall data in Hindi
- [ ] Cross-language recall works
- [ ] Data persists across restarts
- [ ] Multiple keys stored correctly

### Performance
- [ ] Greetings <50ms
- [ ] Time queries <50ms
- [ ] Simple recalls <100ms
- [ ] LLM queries 2-4s
- [ ] No memory leaks
- [ ] Server stable under load

---

## Sample Test Session

```
User: Hello
Bot: Hello! How can I help you today?

User: Remember my name is Prem
Bot: Got it! I've remembered that your name is Prem.

User: Remember my age is 25
Bot: Got it! I've remembered that your age is 25.

User: What is my name?
Bot: Prem

User: What is my age?
Bot: 25

User: नमस्ते
Bot: नमस्ते! मैं आपकी सहायता के लिए यहाँ हूँ।

User: याद रखना मेरा शहर मुंबई है
Bot: समझ गया! मैंने याद रख लिया कि आपका city मुंबई है।

User: मेरा शहर क्या है?
Bot: मुंबई

User: What time is it?
Bot: The current time is 5:45 PM.

User: Calculate 100 + 50
Bot: 150

User: Goodbye
Bot: Goodbye! Have a great day!
```
