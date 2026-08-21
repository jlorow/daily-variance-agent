import sys
with open("test_adc_result.txt", "w") as f:
    try:
        f.write("Importing google.genai...\n")
        f.flush()
        from google import genai
        f.write("Creating Vertex AI client...\n")
        f.flush()
        c = genai.Client(vertexai=True, project='clickhousetrack', location='us-central1')
        f.write("Calling generate_content...\n")
        f.flush()
        r = c.models.generate_content(model='gemini-2.0-flash', contents='Say hello from ADC')
        f.write(f"SUCCESS: {r.text}\n")
    except Exception as e:
        f.write(f"ERROR: {type(e).__name__}: {e}\n")
        import traceback
        traceback.print_exc(file=f)