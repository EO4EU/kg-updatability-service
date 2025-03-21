from fastapi import FastAPI,BackgroundTasks
from threading import Lock
import subprocess
import os
import boto3
from botocore.exceptions import NoCredentialsError
import shutil
import datetime
from functools import partial
from botocore.client import Config


app = FastAPI()


isRunning = False

mutex = Lock()

def make_directory():
    base_path = "/app/data" 

    folder_name= datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")

    full_path = os.path.join(base_path, folder_name)

    os.makedirs(full_path, exist_ok=True)
    return full_path


def upload_directory_to_s3(s3_prefix='data/resources.dev/updates/',force_path_style=False):
    local_directory='/app/data'
    force_path = os.environ.get('KG_S3_ForcePathStyle') 
    dev_env = os.environ.get('KG_DEV_MODE') 
    if dev_env == "false":
        s3_prefix='data/resources/updates/'
    if force_path == "true":
        force_path_style=True

    bucket_name = os.environ.get('KG_S3_BucketName')

    try:
        s3_client = boto3.client(
        's3',
        endpoint_url=os.environ.get('KG_S3_Endpoint'),
        aws_access_key_id=os.environ.get('KG_S3_AccessKey'),
        aws_secret_access_key=os.environ.get('KG_S3_SecretKey'),
        config=Config(s3={'addressing_style': 'path' if force_path_style else 'auto'})
        )
    except Exception as e:
        print("An error occurred:", e)
        return

    for root, dirs, files in os.walk(local_directory):
        for file in files:
            local_path = os.path.join(root, file)
            relative_path = os.path.relpath(local_path, local_directory)
            s3_path = os.path.join(s3_prefix, relative_path).replace("\\", "/")  # For Windows compatibility

            try:
                print(f"Uploading {local_path} to s3://{bucket_name}/{s3_path}")
                s3_client.upload_file(local_path, bucket_name, s3_path)
            except FileNotFoundError:
                print(f"File not found: {local_path}")
            except NoCredentialsError:
                print("AWS credentials not found.")
                return
            except Exception as e:
                print("An error occurred in uploading:", e)


    # Delete the local directory after upload
    try:
        shutil.rmtree(local_directory)
        print(f"Deleted local directory: {local_directory}")
    except Exception as e:
        print(f"Failed to delete local directory: {e}")
    


@app.get("/upload")
async def trigger_upload(background_tasks: BackgroundTasks):
    global isRunning
    mutex.acquire()
    if isRunning:
        mutex.release()
        return {"status": "server already running another task"}
    
    isRunning = True
    mutex.release()
    upload_directory_to_s3() 
    mutex.acquire()
    isRunning = False
    mutex.release()
    return {"status": "ok"}


def run_atmosphere_script(path):
    global isRunning
    subprocess.run(["python3", "atmosphere/atmosphereScrape.py","--path", path])
    mutex.acquire()
    isRunning = False
    mutex.release()

@app.get("/run-atmosphere")
async def trigger_atmosphere_script(background_tasks: BackgroundTasks):
    global isRunning
    mutex.acquire()
    if isRunning:
        mutex.release()
        return {"status": "server already running another task"}
    
    isRunning = True
    mutex.release()
    path=make_directory()
    background_tasks.add_task(partial(run_atmosphere_script, path))
    return {"directory": path}

def run_climate_script(path):
    global isRunning
    subprocess.run(["python3", "climate/climateScrape.py","--path", path])
    mutex.acquire()
    isRunning = False
    mutex.release()


@app.get("/run-climate")
async def trigger_climate_script(background_tasks: BackgroundTasks):
    global isRunning
    mutex.acquire()
    if isRunning:
        mutex.release()
        return {"status": "server already running another task"}
    
    isRunning = True
    mutex.release()
    path=make_directory()
    background_tasks.add_task(partial(run_climate_script, path))
    return {"directory": path}


def run_inspire_script(path):
    global isRunning
    subprocess.run(["python3", "inspire/scrapeInspire.py","--path", path])
    mutex.acquire()
    isRunning = False
    mutex.release()


@app.get("/run-inspire")
async def trigger_inspire_script(background_tasks: BackgroundTasks):
    global isRunning
    mutex.acquire()
    if isRunning:
        mutex.release()
        return {"status": "server already running another task"}
    
    isRunning = True
    mutex.release()
    path=make_directory()
    background_tasks.add_task(partial(run_inspire_script, path))
    return {"directory": path}


def run_land_script(path):
    global isRunning
    subprocess.run(["python3", "land/landScrape.py","--path", path])
    mutex.acquire()
    isRunning = False
    mutex.release()


@app.get("/run-land")
async def trigger_land_script(background_tasks: BackgroundTasks):
    global isRunning
    mutex.acquire()
    if isRunning:
        mutex.release()
        return {"status": "server already running another task"}
    
    isRunning = True
    mutex.release()
    path=make_directory()
    background_tasks.add_task(partial(run_land_script, path))
    return {"directory": path}

def run_marine_script(path):
    global isRunning
    subprocess.run(["python3", "marine/marineScrape.py","--path", path])
    mutex.acquire()
    isRunning = False
    mutex.release()


@app.get("/run-marine")
async def trigger_marine_script(background_tasks: BackgroundTasks):
    global isRunning
    mutex.acquire()
    if isRunning:
        mutex.release()
        return {"status": "server already running another task"}
    
    isRunning = True
    mutex.release()
    path=make_directory()
    background_tasks.add_task(partial(run_marine_script, path))
    return {"directory": path}

def run_all_scripts(path):
    global isRunning
    subprocess.run(["python3", "atmosphere/atmosphereScrape.py","--path", path])
    subprocess.run(["python3", "climate/climateScrape.py","--path", path])
    subprocess.run(["python3", "inspire/scrapeInspire.py","--path", path])
    subprocess.run(["python3", "land/landScrape.py","--path", path])
    subprocess.run(["python3", "marine/marineScrape.py","--path", path])
    upload_directory_to_s3()
    mutex.acquire()
    isRunning = False
    mutex.release()



@app.get("/run-all")
async def trigger_all_scripts(background_tasks: BackgroundTasks):
    global isRunning
    mutex.acquire()
    if isRunning:
        mutex.release()
        return {"status": "server already running another task"}
    
    isRunning = True
    mutex.release()
    path=make_directory()
    background_tasks.add_task(partial(run_all_scripts, path))
    return {"directory": path}