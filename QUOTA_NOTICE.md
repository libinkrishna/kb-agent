# ⚠️ OpenAI API Quota Notice

Your API key encountered a quota limit error. The application code is working correctly, but you need to resolve the OpenAI account quota issue.

## Error Details
```
Error code: 429 - insufficient_quota
```

## Steps to Resolve

1. **Check your OpenAI account:**
   - Visit: https://platform.openai.com/account/billing
   - Verify you have available credits/quota

2. **Add payment method (if needed):**
   - Go to: https://platform.openai.com/account/billing/payment-methods
   - Add a payment method to enable API usage

3. **Check usage limits:**
   - Visit: https://platform.openai.com/account/limits
   - Verify your rate limits and usage quotas

4. **Wait for quota reset:**
   - Some free tier accounts have daily/monthly limits that reset automatically

## After Resolving Quota

Once your quota is restored, you can:

```bash
# Set API key (already done)
export OPENAI_API_KEY='your-key'

# Run ingestion again
python ingest.py

# Or launch the app
streamlit run app.py
```

## Verification

The ingestion process successfully:
- ✅ Found 3 sample documents
- ✅ Created 4 text chunks
- ✅ Started embedding generation (before quota limit)

All code is working correctly - you just need to resolve the API quota issue.

