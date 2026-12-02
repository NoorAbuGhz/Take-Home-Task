FROM python                    
WORKDIR /Take-Home-Task                               
COPY requirements.txt .                    
RUN pip install -r requirements.txt        
COPY gateway.py index.html ./                  
CMD ["uvicorn", "gateway:app", "--host", "0.0.0.0", "--port", "8080"]   