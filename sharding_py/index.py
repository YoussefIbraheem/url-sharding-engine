import asyncio
import psycopg
import validators
import hashlib
import base64
from uhashring import HashRing


hash_ring = HashRing(["5432", "5433", "5434"])


def get_url_id(url: str):
    hashed_url = base64.b64encode(hashlib.sha256(url.encode("utf-8")).digest())
    return hashed_url[:5]


async def read_shard():

    url_id = input("Enter URL ID")
    
    target_server = hash_ring.get_node(url_id.encode("utf-8"))

    async with await psycopg.AsyncConnection.connect(
        f"user=postgres port={target_server} host=172.17.0.1 dbname=postgres",
    ) as aconn:
        async with aconn.cursor() as cur:
            try:
                query = "SELECT * FROM url_table WHERE url_id=%s"

                data = await cur.execute(query=query, params=(url_id,))
                
                url = await data.fetchone()

                results = {
                    "status": "success",
                    "url": url,
                    "target_server": target_server,
                }

                return results
            except Exception as e:
                raise ValueError({"error": e})


async def write_shard():

    entered_url = input("Enter Your Url")

    if not validators.url(entered_url):
        print("Operation Failed! Wrong URL enterd")
        return

    url_id = get_url_id(entered_url)

    target_server = hash_ring.get_node(url_id)

    async with await psycopg.AsyncConnection.connect(
        f"user=postgres port={target_server} host=172.17.0.1 dbname=postgres",
    ) as aconn:
        async with aconn.cursor() as cur:
            try:
                query = "INSERT INTO url_table(url,url_id) VALUES(%s,%s)"

                data = (str(entered_url), url_id.decode("utf-8"))

                await cur.execute(query=query, params=data)

                results = {
                    "status": "success",
                    "url_id": url_id.decode("utf-8"),
                    "target_server": target_server,
                }

                return results
            except Exception as e:
                raise ValueError({"error": e})


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    selected_operation = input("enter desired operation (read,write)")
    if selected_operation == "write":
        try:
            result = loop.run_until_complete(write_shard())
            print(result)
        except KeyboardInterrupt:
            pass
    elif selected_operation == "read":
        try:
            result = loop.run_until_complete(read_shard())
            print(result)
        except KeyboardInterrupt:
            pass
    else:
        print("Failed operation. Aborting...")
        
