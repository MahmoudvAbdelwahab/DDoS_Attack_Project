from fastapi import FastAPI, BackgroundTasks
import joblib
import yaml
import pandas as pd
from mitigator import block_ip

app = FastAPI()
config = yaml.safe_load(open('config.yaml'))
model = joblib.load(config['model_path'])
TH = config.get('alert_threshold', 0.6)

@app.post('/submit_flow')
async def submit_flow(flow: dict, background: BackgroundTasks):
    X = pd.DataFrame([flow])
    prob = model.predict_proba(X)[:,1][0]
    if prob >= TH and config['mitigation']['enabled']:
        src = flow.get('src')
        background.add_task(block_ip, src, config['mitigation'])
    return {'score': float(prob), 'blocked': prob>=TH}

@app.get('/health')
async def health():
    return {'status':'ok'}
