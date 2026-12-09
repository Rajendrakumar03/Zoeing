import logging
import time
import numpy as np
from google import genai
from google.genai import errors, types 
import configs as cfg


from v1.models.rag_models import EMBED_DIM


log =logging.getLogger(__name__)

_client = None
BATCH_SIZE = cfg.BATCH_SIZE
RETRYABLE =  cfg.RETRYABLE
MAX_ATTEMPTS = cfg.MAX_ATTEMPTS


def get_client():
    global _client
    if _client is None:
        if not cfg.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set")
        _client = genai.Client(api_key=cfg.GEMINI_API_KEY)

    return _client

def _call_with_retry(fn,**kwargs):

    for attempt in range(MAX_ATTEMPTS):
        try:
            return fn(**kwargs)
        except errors.APIError as e:
            if e.code not in RETRYABLE or attempt == MAX_ATTEMPTS -1:
                raise
            wait = 2 ** (attempt+1)
            log.warning("Gemai error %s,retrying in %ss",e.code,wait)
            time.sleep(wait)

def _normalize(values):
    arr = np.asarray(values,dtype=np.float32)
    return arr / np.linalg.norm(arr)

def _embed(texts,task_type):
    out = []
    client = get_client()

    for i in range(0,len(texts),BATCH_SIZE):
        res = _call_with_retry(
            client.models.embed_content,
            model = cfg.EMBED_MODEL,
            contents = texts[i:i+BATCH_SIZE],
            config = types.EmbedContentConfig(task_type=task_type,output_dimensionality= EMBED_DIM),
        )
        out.extend(_normalize(e.values) for e in res.embeddings)
    return out


def embed_documents(texts):
    """For indexing documents"""
    return _embed(texts,"RETRIEVAL_DOCUMENT")

def embed_query(text):
    """For searching"""
    return _embed([text],"RETRIEVAL_QUERY")[0]

def generate(prompt, system, *, response_mime_type=None):
    res = _call_with_retry(
        get_client().models.generate_content,
        model = cfg.GEN_MODEL,
        contents = prompt,
        config = types.GenerateContentConfig(system_instruction=system, temperature=0.2, response_mime_type=response_mime_type),
    )
    return (res.text or "").strip()



