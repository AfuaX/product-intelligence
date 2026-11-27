import json
import os
import urllib.request
import urllib.error


def investigate(provider, evidence):
    prompt = ('Suggest concrete verification steps using only these aggregate metrics. '
              'Do not infer causality or invent evidence. Data: ' + json.dumps(evidence))
    if provider == 'Gemini':
        key = os.getenv('GEMINI_API_KEY')
        if not key:
            raise ValueError('Set GEMINI_API_KEY in .env and recreate the app container.')
        model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
        url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
        req = urllib.request.Request(url, data=json.dumps({'contents':[{'parts':[{'text':prompt}]}]}).encode(), headers={'Content-Type':'application/json','x-goog-api-key':key}, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                result = json.load(response)
        except urllib.error.HTTPError as exc:
            raise ValueError(f'Gemini HTTP {exc.code}: check key, model availability and quota.') from None
        parts = result.get('candidates', [{}])[0].get('content', {}).get('parts', []) if result.get('candidates') else []
        return '\n'.join(p['text'] for p in parts if 'text' in p and not p.get('thought')) or 'No text returned by Gemini.'
    if provider == 'OpenAI':
        if not os.getenv('OPENAI_API_KEY'):
            raise ValueError('Set OPENAI_API_KEY in .env and recreate the app container.')
        from openai import OpenAI
        result = OpenAI(timeout=60).chat.completions.create(model=os.getenv('OPENAI_MODEL','gpt-4.1-mini'),messages=[{'role':'user','content':prompt}])
        return result.choices[0].message.content
    return f"Observed CTR: {evidence['ctr']:.2%}; flagged days: {evidence['flagged_days']}. Check event volumes, category mix, missing records and baseline stability before drawing conclusions."
