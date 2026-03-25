import pandas as pd 
import numpy as np

##creation dataframe 
doc1=np.array([1,2,3,4])
doc2=np.array([2,4,8,9])
key1=np.array(["a","b","c","d"])
key2=np.array(["b","c","a","d"])

data_dict1={"index":key1,"value":doc1}
data1=pd.DataFrame.from_dict(data_dict1)
data1_ind=data1.set_index(keys="index")

data_dict2={"index":key2,"value":doc2}
data2=pd.DataFrame.from_dict(data_dict2)
data2_ind2=data2.set_index(keys="index")
print(data2_ind2)

data=data2_ind2.merge(data1_ind,"outer","index")
print(data)

data=pd.DataFrame()
data=data.merge(data1,"outer","index")


datafr1=pd.DataFrame([{column1:key1},{column2:doc1}],axis=1)
print(datafr1)
datafr1=datafr1.set_index(keys="key1",inplace=True)
print(datafr1)
datafr2=pd.DataFrame([key2,doc2])
colone1="doc1"
colone2="doc2"

data_fr=pd.concat([datafr1,datafr2],axis=1,join="outer",keys="key1")
dataframe=pd.DataFrame({colone1:doc1,colone2:doc2})

print(dataframe)
