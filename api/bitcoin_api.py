import requests
import json
import models.bitcoin as btc
from models.bitcoin import Bitcoin

# 비트코인 리스트 정보 가져오기
def fetch_bitcoin_list() :
    url = "https://api.upbit.com/v1/market/all?is_details=false"
    headers = {"accept": "application/json"}
    try :
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        bitcoin_list = json.loads(response.text)
        krw_bitcoin_list = []
        for bitcoin in bitcoin_list :
            # 원화로 구매할 수 있는 종류만 리스트에 담기
            if bitcoin["market"].startswith("KRW-") :
                krw_bitcoin_list.append(btc.Bitcoin(bitcoin["market"], bitcoin["korean_name"], bitcoin["english_name"]))

        krw_bitcoin_list.sort(key=lambda x: x.korean_name)
    except :
        print("error : fetch_bitcoin_list")

    return krw_bitcoin_list

# 비트코인 상세 정보 가져오기
def fetch_details_bitcoin(choice_bitcoin) :
    url = "https://api.upbit.com/v1/ticker?markets=" + choice_bitcoin.market
    headers = {"accept": "application/json"}
    try :
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        details_info = json.loads(response.text)[0]

        choice_bitcoin.insert_bitcoin_details(
            trade_price= int(details_info["trade_price"]),
            change=details_info["change"],
            signed_change_rate=details_info["signed_change_rate"],
            timestamp=details_info["timestamp"]
        )
    except Exception as e:
        print("error : fetch_detail_bitcoin")
    return choice_bitcoin

# 현재 가지고 있는 비트코인 리스트 조회(리팩토링해야할 것)
def fetch_has_details_bitcoin(markets) :
    if markets :
        url = "https://api.upbit.com/v1/ticker?markets=" + markets
        headers = {"accept": "application/json"}
        try :
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            details_info = json.loads(response.text)

            has_bitcoin_list = []
            for detail in details_info :
                bitcoin = Bitcoin(detail["market"], "", "")
                has_bitcoin_list.append(bitcoin)
                bitcoin.insert_bitcoin_details(detail["trade_price"], "", "", "")
        except Exception as e:
            print("error : fetch_detail_bitcoin")
            return []
        # 비트코인 상세정보 객체화 시키기
        return has_bitcoin_list
    else :
        return []
