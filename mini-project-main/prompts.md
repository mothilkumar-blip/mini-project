# Prompt templates

Run each pair in an AI tool, then score both outputs out of 10 (clarity 3, accuracy 4, format 3).

## 1. Post ideas
**Before:** Give me post ideas.

**After:** You are a social media analyst. Using these top 10 posts: {posts}, write 5 original ideas. Never copy captions. Return JSON with platform, post_type, caption, best_time.

**Score:** before __/10, after __/10

## 2. Explain code
**Before:** Explain this code.

**After:** Explain this Python function to a beginner: its purpose, inputs, output, then each step in order. Code: {code}

**Score:** before __/10, after __/10

## 3. Fix a bug
**Before:** My code is not working.

**After:** I expected {expected} but got {actual}. Here is the code and full error: {code_and_error}. Give the cause, the smallest fix and how to test it.

**Score:** before __/10, after __/10

## 4. Write tests
**Before:** Write tests.

**After:** Write pytest tests for {function}. Cover a normal case, the minimum limit and invalid input. Use only the existing code.

**Score:** before __/10, after __/10

## 5. Summarize
**Before:** Summarize this.

**After:** Summarize {text} in 3 bullet points for a busy trainer, under 60 words. Do not add facts.

**Score:** before __/10, after __/10

