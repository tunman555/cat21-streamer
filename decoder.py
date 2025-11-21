import asterix
import dpkt
import pandas as pd
import os 

os.makedirs("./data", exist_ok=True)
os.makedirs("./decoded", exist_ok=True)
os.makedirs("./concat_df", exist_ok=True)

def flatten_json(y):
    out = {}

    def flatten(x, name=''):
        if type(x) is dict:
            for a in x:
                flatten(x[a], name + str(a) + '_')
        elif type(x) is list:
            i = 0
            for a in x:
                flatten(a, name + str(i) + '_')
                i += 1
        else:
            out[name[:-1]] = x

    flatten(y)
    return out

decoded_data = []
for file in os.listdir('./data/') :
    with open('./data/' + file,'rb') as f:
        pcap = dpkt.pcap.Reader(f)

        for ts,buf in pcap:
            eth = dpkt.ethernet.Ethernet(buf)
        # Parse data
            try:
            #data = eth.ip.udp.data
                parsed = asterix.parse(eth.ip.udp.data)
                flatten_data = flatten_json(parsed[0])
        	
                if flatten_data['category'] == 21:
                     decoded_data.append(flatten_data)
            except:
                continue

    df =pd.DataFrame(decoded_data)    
    df.to_csv('./decoded/' +  file + '.csv')

print("Decode Successful")
files = [f for f in os.listdir('./tmp/') if f.endswith('.csv')]

df_list = []
for file in files:
    file_dir = os.path.join('./tmp/',file)
    df = pd.read_csv(file_dir)
    df_list.append(df)

concat_df = pd.concat(df_list,ignore_index=True)
concat_df.to_csv('./concat_df/' + file[0] + '.csv')
