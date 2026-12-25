#top = cache_r_dm_32b

import cocotb
from cocotb.clock import Clock
from cocotb.handle import LogicObject
from cocotb.triggers import FallingEdge
from spade import SpadeExt


async def reset(s: SpadeExt, clk) -> None:
    s.i.rst = True
    s.i.en = False
    s.i.addr = 0
    s.i.ram.data = 0xDEAD
    await FallingEdge(clk)
    s.i.rst = False

async def init_cache(dut) -> tuple[SpadeExt, LogicObject]:
    s = SpadeExt(dut)
    clk = dut.clk_i
    cocotb.start_soon(Clock(
        clk,
        period=10,
        unit='ns'
    ).start())

    await reset(s, clk)

    return (s, clk)

async def assert_miss(s: SpadeExt, clk, addr: int, values: tuple[int,int,int,int]) -> None:
    base_addr = (addr // 16) * 16
    req_value = values[(addr // 4) % 4]

    await FallingEdge(clk)
    s.i.addr = addr
    s.i.en = True

    # Fetches for miss
    for i in range(4):
        await FallingEdge(clk)
        s.i.ram.addr.assert_eq(base_addr + i*4)
        s.i.ram.data = values[i]
        s.o.valid.assert_eq(False)

    # Flush
    await FallingEdge(clk)
    s.i.ram.data = 0xDEAD
    s.o.valid.assert_eq(False)

    # Should be ready now
    await FallingEdge(clk)
    s.i.en = False
    s.o.valid.assert_eq(True)
    s.o.data.assert_eq(req_value)

async def assert_hit(s: SpadeExt, clk, addr: int, req_value: int) -> None:
    await FallingEdge(clk)
    s.i.addr = addr
    s.i.en = True

    # Should be ready right away
    await FallingEdge(clk)
    s.i.en = False
    s.o.valid.assert_eq(True)
    s.o.data.assert_eq(req_value)

@cocotb.test()
async def idle_none(dut):
    s, clk = await init_cache(dut)

    for _ in range(10):
        await FallingEdge(clk)
        assert s.o.valid == False

@cocotb.test()
async def miss_and_hit(dut):
    s, clk = await init_cache(dut)

    await reset(s, clk)
    await assert_miss(s, clk, 1068, (0x69420, 0x69421, 0x69422, 0x69423))
    await assert_hit(s, clk, 1056, 0x69420)

@cocotb.test()
async def miss_and_replace(dut):
    s, clk = await init_cache(dut)

    await reset(s, clk)
    await assert_miss(s, clk, 1028, (0x69420, 0x69421, 0x69422, 0x69423))
    await assert_miss(s, clk, 0, (0x420, 0x421, 0x422, 0x423))

@cocotb.test()
async def sweep(dut):
    s, clk = await init_cache(dut)

    await reset(s, clk)

    for addr in range(0, 1 << 15, 4):
        hit = (addr % 16) != 0
        await assert_hit(s, clk, addr, addr) if hit else await assert_miss(s, clk, addr, (addr, addr+4, addr+8, addr+12))

@cocotb.test()
async def sweep_every_other(dut):
    s, clk = await init_cache(dut)

    await reset(s, clk)

    for addr in range(0, 1 << 16, 8):
        hit = (addr % 16) != 0
        await assert_hit(s, clk, addr, addr) if hit else await assert_miss(s, clk, addr, (addr, addr+4, addr+8, addr+12))

@cocotb.test()
async def sweep_by_line(dut):
    s, clk = await init_cache(dut)

    await reset(s, clk)

    for addr in range(0, 1 << 17, 16):
        hit = (addr % 16) != 0
        await assert_hit(s, clk, addr, addr) if hit else await assert_miss(s, clk, addr, (addr, addr+4, addr+8, addr+12))

@cocotb.test()
async def sweep_by_cache(dut):
    s, clk = await init_cache(dut)

    await reset(s, clk)

    for addr in range(0, 1 << 21, 256):
        hit = (addr % 16) != 0
        await assert_hit(s, clk, addr, addr) if hit else await assert_miss(s, clk, addr, (addr, addr+4, addr+8, addr+12))

