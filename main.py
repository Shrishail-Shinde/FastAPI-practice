from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
import json
from pydantic import BaseModel,computed_field
from typing import Annotated,Literal,Optional
from pydantic import Field
app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description='Id of the patient', examples =['P001'])]
    name: Annotated[str, Field(...,description='name of the patient')]
    city: Annotated[str, Field(...,description='city where the patient lives')]
    age: Annotated[int, Field(...,gt=0,lt=120,description='age of the patient')]
    gender: Annotated[Literal['male','female','others'], Field(...,description='gender of the patient')]
    height: Annotated[float, Field(...,gt=0,description='height of the patient')]
    weight: Annotated[float,Field(...,gt=0,description='weight of the patient')]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi=round(self.weight / (self.height ** 2), 2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return 'underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Normal'
        else:
            return 'overweight'
        
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str],Field(default=None)]
    city: Annotated[Optional[str],Field(default=None)]
    age: Annotated[Optional[int],Field(default=None)]
    gender: Annotated[Optional[Literal['male','female','others']],Field(default = None)]
    height: Annotated[Optional[float],Field(default=None)]
    weight: Annotated[Optional[float],Field(default=None)]
    



def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)

def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)

    return data

@app.get("/")
def hello():
    return {"message":"patient management sysytem api"}

@app.get("/about")
def about():
    return {"message":"This is a sample FastAPI application for patient management."}

@app.get("/view")
def view():
    data= load_data()
    return data

@app.get("/patient/{patient_id}")
def get_patient(patient_id: str = Path(..., description="the ID of patient is required", examples="P001")):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get("/sort")
def sort_patients(sort_by: str = Query(..., description="feild to sort by"), order_by: str = Query('asc', description = "order in asc or desc")):
    
    vaild_feilds = ['height', 'weight', 'age']
    if sort_by not in vaild_feilds:
        raise HTTPException(status_code=400,detail=f"invalid sort feild add from {valid_feilds}")
    if order_by not in ['asc','desc']:
        raise HTTPException(status_code=400,detail="order by must be 'asc' or 'desc'")
    
    data = load_data()
    sort_order = True if order_by == 'desc' else False
    sorted_data = dict(sorted(data.items(), key=lambda item: item[1][sort_by], reverse=sort_order))
    return sorted_data

@app.post("/create")
def create_patient(patient: Patient):
    data = load_data()
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")

    data[patient.id] = patient.model_dump(exclude={'id'})

    save_data(data)

    return JSONResponse(status_code=201,content = {'message':'patient created successfully'})


@app.put("/edit/{patient_id}")
def update_patient(patient_id: str, patient_update: PatientUpdate):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="patient not found")
    
    existing_patient_data = data[patient_id]
    updated_patient_data = patient_update.model_dump(exclude_unset=True)

    for key,value in updated_patient_data.items():
        existing_patient_data[key] = value

    existing_patient_data['id'] = patient_id
    patient_pydantic_obj = Patient(**existing_patient_data)
    existing_patient_data = patient_pydantic_obj.model_dump(exclude={'id'})
    data[patient_id] = existing_patient_data

    save_data(data)

    return JSONResponse(status_code=200, content={'message':'patient updated successfully'})
    
    
@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):

    data=load_data()


    if patient_id not in data:
        raise HTTPExeception(status_code=404, detail='patient not found')

    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200, content={'message':'patient deleted successfully'}) 

