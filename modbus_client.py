from dataclasses import dataclass
from pymodbus.client import ModbusTcpClient
from pymodbus.pdu import ModbusPDU
from pymodbus.exceptions import MessageRegisterException

IP = "192.168.1.113"
ID = 200
client = ModbusTcpClient(IP)


@dataclass
class Reg:
    name: str
    reg: int
    unit: str
    factor: int
    datatype = client.DATATYPE.UINT32
    count: int = 2
    endian = "little"

regs = [
    Reg("Power OUT -", 14, "kW", factor=1000),
    Reg("Power IN +", 22, "kW", factor=1000),
    Reg("Reac OUT -", 30, "kVAr", factor=1000),
    Reg("Reac IN +", 38, "kVAr", factor=1000),
    Reg("V1", 46, "V", factor=10),
    Reg("V2", 48, "V", factor=10),
    Reg("V3", 50, "V", factor=10),
    Reg("I1", 0, "A", factor=10),
    Reg("I2", 2, "A", factor=10),
    Reg("I3", 4, "A", factor=10),
]

def read_and_convert(regs: list[Reg]) -> list:
    data = read_raw_multi(regs)
    res = convert(regs, data)
    return res

def _read(reg: Reg)-> ModbusPDU:
    return client.read_input_registers(address=reg.reg, count=reg.count, device_id=ID)

def read_raw_multi(regs: list[Reg]) -> list[ModbusPDU]:
    client.connect()
    res = [
            _read(r)
            for r
            in regs
        ]
    client.close()
    return res

def convert(regs: list[Reg], data: list) -> list:
    return [ 
        client.convert_from_registers(data[i].registers, regs[i].datatype, regs[i].endian) / regs[i].factor
        for i
        in range(len(regs)) 
        ] 


if __name__ == "__main__":
    from time import sleep
    from datetime import datetime as dt
    import logging
    import logging.config
    logging.config.dictConfig({"version": 1, "disable_existing_loggers": True})
    logname = dt.now().isoformat(timespec="seconds") + ".json"
    logging.basicConfig(filename=logname,
                        filemode='a',
                        format='{"%(asctime)s": %(message)s},',
                        datefmt='%Y-%m-%d %H:%M:%S',
                        level=logging.INFO)

    n = 0
    while 1:
        try:
            data = read_raw_multi(regs)
            d = convert(regs, data)
            logging.info(d)
            t = f"{n}:    "
            for i in range(len(data)):
                t += f"{regs[i].name}: {d[i]}  "
            print(t)
        except Exception as e:
            print(e)
            logging.error(e)
        n += 1
        sleep(5)
