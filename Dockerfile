FROM ollama/ollama:latest AS ollama
RUN rm -rf /usr/lib/ollama/cuda* /usr/lib/ollama/rocm* /usr/lib/ollama/vulkan* /usr/lib/ollama/mlx*

FROM python:3.12-slim
COPY --from=ollama /usr/bin/ollama /usr/bin/ollama
COPY --from=ollama /usr/lib/ollama /usr/lib/ollama

ENV OLLAMA_MODELS=/models
ENV OLLAMA_KEEP_ALIVE=-1
ENV OLLAMA_NUM_THREADS=2
ENV OLLAMA_NUM_CTX=2048

RUN ollama serve & \
    OLLAMA_PID=$! && \
    until ollama list >/dev/null 2>&1; do sleep 1; done && \
    ollama pull qwen2.5:1.5b && \
    kill $OLLAMA_PID

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .

EXPOSE 8501
CMD ["sh", "-c", "ollama serve & exec streamlit run app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true"]
