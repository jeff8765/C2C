# -*- coding: ascii -*-
"""Engine rebuilt10: packed saves + a faster unit save ("save speed, step 2", 2026-11-19).

After rebuilt9 (apply_patches9save.py) a save of the player's game still took about 2.9 s.  Profile
(bench\\out\\sv9_prof6, sampler): 66 % of it inside the exe's own zlib (deflate level 6 of the 42 MB the DLL hands
over, in a 2005 build of zlib), 16 % in CvUnit::write looking up every unit combat class of every unit about fourteen
times in the unit's std::map (28 million lookups per save).

1. Packed stream.  The three big top-level objects - every CvPlayerAI, every CvTeamAI, every CvMap - are written into
   a memory stream (HzPackStream) instead of the exe's stream; every megabyte of it is packed in the DLL with a small
   LZ packer (LZ4 block layout, in the patch itself) and handed to the exe as one block of bytes.  The exe then only
   deflates 2.8 MB instead of 42 MB.  A tagged marker element "HzPack::iPacked" in front tells the reader; a save
   without the marker (any older DLL) is read from the exe's stream exactly as before.
   Layout after the marker, raw in the exe's stream: blocks of [int magic, int rawLen, int storedLen, int method,
   bytes], method 0 = stored, 2 = LZ; the end is [int magic, int 0].
   Measured with the game's zlib1.dll standing in for the exe (savetools\\packtest\\lz_eval.cpp), 42 MB save body:
   raw -> exe deflate 1.6 s; zlib level 1 in the DLL + exe 0.65 s; LZ + exe 0.43 s (and the smallest file).
2. CvUnit::write: the fourteen loops over all unit combat classes skip a class at once when the unit has no entry for
   it in its own map - unless the unit stands under a commander, because the getters then add the commander's values
   (old behaviour kept as it is).  The output is byte for byte what the loops wrote before.

A save written by this DLL does not load in an older DLL.

    python apply_patches10pack.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches10pack.py --check --src=<copy>\\Sources    report only
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = '--check' in sys.argv
TAG = 'Horizons packed save (rebuilt10)'


def tabs(text):
    out = []
    for line in text.split('\n'):
        n = 0
        while line.startswith('    ', n * 4):
            n += 1
        out.append('\t' * n + line[n * 4:])
    return '\n'.join(out)


HEADER = tabs('''#pragma once

// ''' + TAG + '''.  See HorizonsDev\\engine\\apply_patches10pack.py.
//
// HzPackStream is an FDataStreamBase that lives in memory.  Writing: everything put into it is collected, packed
// a megabyte at a time (a small LZ packer) and written to the real stream as blocks of bytes.
// Reading: the blocks are taken from the real stream and unpacked as the reader asks for data.
// HzPackedWrite / HzPackedRead are the guards a top-level write() / read() puts on its stack.

#ifndef HZ_PACK_STREAM_H
#define HZ_PACK_STREAM_H

class CvTaggedSaveFormatWrapper;

class HzPackStream : public FDataStreamBase
{
public:
    HzPackStream(FDataStreamBase* pReal, bool bWrite);
    virtual ~HzPackStream();

    void finishWrite();
    void finishRead();

    virtual void        Rewind();
    virtual bool        AtEnd();
    virtual void        FastFwd();
    virtual uint32_t    GetPosition() const;
    virtual void        SetPosition(uint32_t position);
    virtual void        Truncate();
    virtual void        Flush();
    virtual uint32_t    GetEOF() const;
    virtual uint32_t    GetSizeLeft() const;
    virtual void        CopyToMem(void* mem);

    virtual uint32_t    WriteString(const wchar_t* szName);
    virtual uint32_t    WriteString(const char* szName);
    virtual uint32_t    WriteString(const std::string& szName);
    virtual uint32_t    WriteString(const std::wstring& szName);
    virtual uint32_t    WriteString(int count, std::string values[]);
    virtual uint32_t    WriteString(int count, std::wstring values[]);

    virtual uint32_t    ReadString(char* szName);
    virtual uint32_t    ReadString(wchar_t* szName);
    virtual uint32_t    ReadString(std::string& szName);
    virtual uint32_t    ReadString(std::wstring& szName);
    virtual uint32_t    ReadString(int count, std::string values[]);
    virtual uint32_t    ReadString(int count, std::wstring values[]);

    virtual char*       ReadString();
    virtual wchar_t*    ReadWideString();

    virtual void        Read(char*);
    virtual void        Read(uint8_t*);
    virtual void        Read(int count, char values[]);
    virtual void        Read(int count, uint8_t values[]);
    virtual void        Read(bool*);
    virtual void        Read(int count, bool values[]);
    virtual void        Read(short* s);
    virtual void        Read(uint16_t* s);
    virtual void        Read(int count, short values[]);
    virtual void        Read(int count, uint16_t values[]);
    virtual void        Read(int* i);
    virtual void        Read(uint32_t* i);
    virtual void        Read(int count, int values[]);
    virtual void        Read(int count, uint32_t values[]);

    virtual void        Read(long* l);
    virtual void        Read(unsigned long* l);
    virtual void        Read(int count, long values[]);
    virtual void        Read(int count, unsigned long values[]);

    virtual void        Read(float* value);
    virtual void        Read(int count, float values[]);

    virtual void        Read(double* value);
    virtual void        Read(int count, double values[]);

    virtual void        Write(char value);
    virtual void        Write(uint8_t value);
    virtual void        Write(int count, const char values[]);
    virtual void        Write(int count, const uint8_t values[]);

    virtual void        Write(bool value);
    virtual void        Write(int count, const bool values[]);

    virtual void        Write(short value);
    virtual void        Write(uint16_t value);
    virtual void        Write(int count, const short values[]);
    virtual void        Write(int count, const uint16_t values[]);

    virtual void        Write(int value);
    virtual void        Write(uint32_t value);
    virtual void        Write(int count, const int values[]);
    virtual void        Write(int count, const uint32_t values[]);

    virtual void        Write(long value);
    virtual void        Write(unsigned long value);
    virtual void        Write(int count, const long values[]);
    virtual void        Write(int count, const unsigned long values[]);

    virtual void        Write(float value);
    virtual void        Write(int count, const float values[]);

    virtual void        Write(double value);
    virtual void        Write(int count, const double values[]);

private:
    void put(const void* pData, size_t iBytes);
    void get(void* pData, size_t iBytes);
    void grow(size_t iBytes);
    void flushBlock();
    bool nextBlock();
    int getLength();

    FDataStreamBase* m_pReal;
    bool m_bWrite;
    bool m_bEnd;
    uint8_t* m_pData;
    size_t m_iSize;
    size_t m_iCapacity;
    size_t m_iPos;
    std::vector<uint8_t> m_packed;
};

class HzPackedWrite
{
public:
    HzPackedWrite(CvTaggedSaveFormatWrapper& wrapper, FDataStreamBase* pReal);
    ~HzPackedWrite();
    FDataStreamBase* stream() const { return m_pPack != NULL ? static_cast<FDataStreamBase*>(m_pPack) : m_pReal; }
private:
    CvTaggedSaveFormatWrapper& m_wrapper;
    FDataStreamBase* m_pReal;
    HzPackStream* m_pPack;
};

class HzPackedRead
{
public:
    HzPackedRead(CvTaggedSaveFormatWrapper& wrapper, FDataStreamBase* pReal);
    ~HzPackedRead();
    FDataStreamBase* stream() const { return m_pPack != NULL ? static_cast<FDataStreamBase*>(m_pPack) : m_pReal; }
private:
    CvTaggedSaveFormatWrapper& m_wrapper;
    FDataStreamBase* m_pReal;
    HzPackStream* m_pPack;
};

#endif // HZ_PACK_STREAM_H
''')


def scalar_rw():
    out = []
    for t in ('char', 'uint8_t', 'bool', 'short', 'uint16_t', 'int', 'uint32_t', 'long', 'unsigned long', 'float', 'double'):
        out.append('void HzPackStream::Read(%s* pValue) { get(pValue, sizeof(%s)); }' % (t, t))
        out.append('void HzPackStream::Read(int count, %s values[]) { if (count > 0) get(values, count * sizeof(%s)); }' % (t, t))
        out.append('void HzPackStream::Write(%s value) { put(&value, sizeof(%s)); }' % (t, t))
        out.append('void HzPackStream::Write(int count, const %s values[]) { if (count > 0) put(values, count * sizeof(%s)); }' % (t, t))
    return '\n'.join(out)


IMPL = tabs('''

// ---------------------------------------------------------------------------------------------------------------------
// ''' + TAG + '''.  See HorizonsDev\\engine\\apply_patches10pack.py and HzPackStream.h.
// ---------------------------------------------------------------------------------------------------------------------
#include "HzPackStream.h"
#include "CvTaggedSaveFormatWrapper.h"
#include <stdexcept>

namespace
{
    const int HZ_PACK_MAGIC = 0x4B50485A;       // "ZHPK"
    const size_t HZ_PACK_BLOCK = 1 << 20;       // a block is packed and handed on when this much has gathered
    const int HZ_PACK_MAX = 1 << 27;            // sanity limit for a length read from a save
    const int HZ_PACK_STORED = 0;
    const int HZ_PACK_LZ = 2;                   // (1 was a zlib variant that was measured and never shipped)

    void hzPackFail(const char* szWhy)
    {
        ::MessageBoxA(NULL, szWhy, "Unreadable Save Game!", MB_OK);
        throw std::invalid_argument(szWhy);
    }

    // A small byte-oriented LZ packer in the LZ4 block layout: sequences of
    //   token (high nibble: literal count, low nibble: match length - 4; 15 = more length bytes follow, each is
    //   added, 255 = go on), the literals, a 2-byte little-endian match offset (1..65535), the extra match length;
    // the last sequence holds literals only.  Greedy, one 64K-entry hash table, no dependencies.  Measured on the
    // player's save with the game's own zlib1.dll doing the exe's part: 42 MB -> 2.8 MB in 0.09 s, and the exe's
    // deflate of that takes 0.34 s instead of 1.6 s for the raw data (HorizonsDev\\engine\\savetools\\packtest).
    // hzLzPack needs room for iBytes + iBytes / 255 + 16 bytes.  hzLzUnpack checks every length against both buffers.
    inline uint32_t hzLzRead32(const uint8_t* p)
    {
        uint32_t v;
        memcpy(&v, p, 4);
        return v;
    }

    inline uint8_t* hzLzLength(uint8_t* op, size_t iLength)
    {
        while (iLength >= 255)
        {
            *op++ = 255;
            iLength -= 255;
        }
        *op++ = (uint8_t)iLength;
        return op;
    }

    size_t hzLzPack(const uint8_t* pSrc, size_t iBytes, uint8_t* pDst)
    {
        static uint32_t s_aiTable[1 << 16];
        const uint8_t* ip = pSrc;
        const uint8_t* anchor = pSrc;
        const uint8_t* const iend = pSrc + iBytes;
        uint8_t* op = pDst;
        if (iBytes >= 16)
        {
            memset(s_aiTable, 0, sizeof(s_aiTable));
            const uint8_t* const mflimit = iend - 12;       // no match starts after this
            const uint8_t* const matchlimit = iend - 5;     // a match never covers the last 5 bytes
            while (ip < mflimit)
            {
                const uint32_t iSeq = hzLzRead32(ip);
                const uint32_t iHash = (iSeq * 2654435761u) >> 16;
                const uint8_t* ref = pSrc + s_aiTable[iHash];
                s_aiTable[iHash] = (uint32_t)(ip - pSrc);
                if (ref < ip && (size_t)(ip - ref) <= 65535 && hzLzRead32(ref) == iSeq)
                {
                    const uint8_t* mp = ref + 4;
                    const uint8_t* p = ip + 4;
                    while (p < matchlimit && *p == *mp)
                    {
                        p++;
                        mp++;
                    }
                    const size_t iLiterals = (size_t)(ip - anchor);
                    const size_t iMatch = (size_t)(p - ip) - 4;
                    uint8_t* token = op++;
                    if (iLiterals >= 15)
                    {
                        *token = (uint8_t)(15 << 4);
                        op = hzLzLength(op, iLiterals - 15);
                    }
                    else
                    {
                        *token = (uint8_t)(iLiterals << 4);
                    }
                    memcpy(op, anchor, iLiterals);
                    op += iLiterals;
                    const size_t iOffset = (size_t)(ip - ref);
                    *op++ = (uint8_t)(iOffset & 255);
                    *op++ = (uint8_t)(iOffset >> 8);
                    if (iMatch >= 15)
                    {
                        *token |= 15;
                        op = hzLzLength(op, iMatch - 15);
                    }
                    else
                    {
                        *token |= (uint8_t)iMatch;
                    }
                    ip = p;
                    anchor = p;
                }
                else
                {
                    ip++;
                }
            }
        }
        const size_t iLast = (size_t)(iend - anchor);
        uint8_t* token = op++;
        if (iLast >= 15)
        {
            *token = (uint8_t)(15 << 4);
            op = hzLzLength(op, iLast - 15);
        }
        else
        {
            *token = (uint8_t)(iLast << 4);
        }
        memcpy(op, anchor, iLast);
        op += iLast;
        return (size_t)(op - pDst);
    }

    bool hzLzUnpack(const uint8_t* pSrc, size_t iPacked, uint8_t* pDst, size_t iBytes)
    {
        const uint8_t* ip = pSrc;
        const uint8_t* const iend = pSrc + iPacked;
        uint8_t* op = pDst;
        uint8_t* const oend = pDst + iBytes;
        while (ip < iend)
        {
            const unsigned iToken = *ip++;
            size_t iLiterals = iToken >> 4;
            if (iLiterals == 15)
            {
                unsigned iMore;
                do
                {
                    if (ip >= iend)
                    {
                        return false;
                    }
                    iMore = *ip++;
                    iLiterals += iMore;
                }
                while (iMore == 255);
            }
            if (iLiterals > (size_t)(iend - ip) || iLiterals > (size_t)(oend - op))
            {
                return false;
            }
            memcpy(op, ip, iLiterals);
            op += iLiterals;
            ip += iLiterals;
            if (ip >= iend)
            {
                break;      // the last sequence has no match
            }
            if ((size_t)(iend - ip) < 2)
            {
                return false;
            }
            const size_t iOffset = (size_t)ip[0] | ((size_t)ip[1] << 8);
            ip += 2;
            if (iOffset == 0 || iOffset > (size_t)(op - pDst))
            {
                return false;
            }
            size_t iMatch = iToken & 15;
            if (iMatch == 15)
            {
                unsigned iMore;
                do
                {
                    if (ip >= iend)
                    {
                        return false;
                    }
                    iMore = *ip++;
                    iMatch += iMore;
                }
                while (iMore == 255);
            }
            iMatch += 4;
            if (iMatch > (size_t)(oend - op))
            {
                return false;
            }
            const uint8_t* mp = op - iOffset;
            if (iOffset >= iMatch)
            {
                memcpy(op, mp, iMatch);
            }
            else
            {
                for (size_t iByte = 0; iByte < iMatch; iByte++)     // overlapping: byte by byte
                {
                    op[iByte] = mp[iByte];
                }
            }
            op += iMatch;
        }
        return op == oend;
    }
}

HzPackStream::HzPackStream(FDataStreamBase* pReal, bool bWrite)
    : m_pReal(pReal)
    , m_bWrite(bWrite)
    , m_bEnd(false)
    , m_pData(NULL)
    , m_iSize(0)
    , m_iCapacity(0)
    , m_iPos(0)
{
    grow(HZ_PACK_BLOCK + 65536);
}

HzPackStream::~HzPackStream()
{
    delete[] m_pData;
}

void HzPackStream::grow(size_t iBytes)
{
    if (iBytes > m_iCapacity)
    {
        const size_t iNew = std::max(iBytes, m_iCapacity + m_iCapacity / 2);
        uint8_t* pNew = new uint8_t[iNew];
        if (m_iSize > 0)
        {
            memcpy(pNew, m_pData, m_iSize);
        }
        delete[] m_pData;
        m_pData = pNew;
        m_iCapacity = iNew;
    }
}

void HzPackStream::put(const void* pData, size_t iBytes)
{
    if (iBytes == 0)
    {
        return;
    }
    if (m_iSize + iBytes > m_iCapacity)
    {
        grow(m_iSize + iBytes);
    }
    memcpy(m_pData + m_iSize, pData, iBytes);
    m_iSize += iBytes;
    if (m_iSize >= HZ_PACK_BLOCK)
    {
        flushBlock();
    }
}

void HzPackStream::flushBlock()
{
    if (m_iSize == 0)
    {
        return;
    }
    int iMethod = HZ_PACK_STORED;
    const uint8_t* pOut = m_pData;
    int iStored = (int)m_iSize;
    {
        const size_t iBound = m_iSize + m_iSize / 255 + 64;
        if (m_packed.size() < iBound)
        {
            m_packed.resize(iBound);
        }
        const size_t iPacked = hzLzPack(m_pData, m_iSize, &m_packed[0]);
        if (iPacked < m_iSize)
        {
            iMethod = HZ_PACK_LZ;
            pOut = &m_packed[0];
            iStored = (int)iPacked;
        }
    }
    const int iMagic = HZ_PACK_MAGIC;
    const int iRaw = (int)m_iSize;
    m_pReal->Write(iMagic);
    m_pReal->Write(iRaw);
    m_pReal->Write(iStored);
    m_pReal->Write(iMethod);
    m_pReal->Write(iStored, pOut);
    m_iSize = 0;
}

void HzPackStream::finishWrite()
{
    flushBlock();
    const int iMagic = HZ_PACK_MAGIC;
    const int iEnd = 0;
    m_pReal->Write(iMagic);
    m_pReal->Write(iEnd);
}

bool HzPackStream::nextBlock()
{
    m_iSize = 0;
    m_iPos = 0;
    if (m_bEnd)
    {
        return false;
    }
    int iMagic = 0;
    int iRaw = 0;
    m_pReal->Read(&iMagic);
    if (iMagic != HZ_PACK_MAGIC)
    {
        hzPackFail("This save is damaged (a packed block does not start where it should).");
    }
    m_pReal->Read(&iRaw);
    if (iRaw == 0)
    {
        m_bEnd = true;
        return false;
    }
    int iStored = 0;
    int iMethod = 0;
    m_pReal->Read(&iStored);
    m_pReal->Read(&iMethod);
    if (iRaw < 0 || iRaw > HZ_PACK_MAX || iStored <= 0 || iStored > HZ_PACK_MAX
        || (iMethod != HZ_PACK_STORED && iMethod != HZ_PACK_LZ) || (iMethod == HZ_PACK_STORED && iStored != iRaw))
    {
        hzPackFail("This save is damaged (a packed block has an impossible size or an unknown packing).");
    }
    grow((size_t)iRaw);
    if (iMethod == HZ_PACK_STORED)
    {
        m_pReal->Read(iStored, m_pData);
    }
    else
    {
        if (m_packed.size() < (size_t)iStored)
        {
            m_packed.resize((size_t)iStored);
        }
        m_pReal->Read(iStored, &m_packed[0]);
        if (!hzLzUnpack(&m_packed[0], (size_t)iStored, m_pData, (size_t)iRaw))
        {
            hzPackFail("This save is damaged (a packed block does not unpack).");
        }
    }
    m_iSize = (size_t)iRaw;
    return true;
}

void HzPackStream::get(void* pData, size_t iBytes)
{
    uint8_t* pTo = (uint8_t*)pData;
    while (iBytes > 0)
    {
        if (m_iPos >= m_iSize && !nextBlock())
        {
            hzPackFail("This save is damaged (a packed part ends too early).");
        }
        const size_t iNow = std::min(iBytes, m_iSize - m_iPos);
        memcpy(pTo, m_pData + m_iPos, iNow);
        m_iPos += iNow;
        pTo += iNow;
        iBytes -= iNow;
    }
}

void HzPackStream::finishRead()
{
    // whatever the reader left unread is skipped, up to the end mark, so that the real stream stands behind the part
    while (!m_bEnd)
    {
        nextBlock();
    }
}

void HzPackStream::Rewind() { }
bool HzPackStream::AtEnd() { return m_bWrite || (m_bEnd && m_iPos >= m_iSize); }
void HzPackStream::FastFwd() { }
uint32_t HzPackStream::GetPosition() const { return 0; }
void HzPackStream::SetPosition(uint32_t) { }
void HzPackStream::Truncate() { }
void HzPackStream::Flush() { }
uint32_t HzPackStream::GetEOF() const { return 0; }
uint32_t HzPackStream::GetSizeLeft() const { return 0; }
void HzPackStream::CopyToMem(void*) { }

// Strings: an int length in characters (-1 for a null pointer), then the characters without a terminator.
uint32_t HzPackStream::WriteString(const wchar_t* szName)
{
    const int iLength = (szName == NULL ? -1 : (int)wcslen(szName));
    put(&iLength, sizeof(int));
    if (iLength > 0)
    {
        put(szName, iLength * sizeof(wchar_t));
    }
    return 0;
}

uint32_t HzPackStream::WriteString(const char* szName)
{
    const int iLength = (szName == NULL ? -1 : (int)strlen(szName));
    put(&iLength, sizeof(int));
    if (iLength > 0)
    {
        put(szName, iLength);
    }
    return 0;
}

uint32_t HzPackStream::WriteString(const std::string& szName)
{
    const int iLength = (int)szName.length();
    put(&iLength, sizeof(int));
    if (iLength > 0)
    {
        put(szName.data(), iLength);
    }
    return 0;
}

uint32_t HzPackStream::WriteString(const std::wstring& szName)
{
    const int iLength = (int)szName.length();
    put(&iLength, sizeof(int));
    if (iLength > 0)
    {
        put(szName.data(), iLength * sizeof(wchar_t));
    }
    return 0;
}

uint32_t HzPackStream::WriteString(int count, std::string values[])
{
    for (int iString = 0; iString < count; iString++)
    {
        WriteString(values[iString]);
    }
    return 0;
}

uint32_t HzPackStream::WriteString(int count, std::wstring values[])
{
    for (int iString = 0; iString < count; iString++)
    {
        WriteString(values[iString]);
    }
    return 0;
}

int HzPackStream::getLength()
{
    int iLength = 0;
    get(&iLength, sizeof(int));
    if (iLength < -1 || iLength > HZ_PACK_MAX)
    {
        hzPackFail("This save is damaged (a text has an impossible length).");
    }
    return iLength;
}

uint32_t HzPackStream::ReadString(char* szName)
{
    const int iLength = getLength();
    if (iLength > 0)
    {
        get(szName, iLength);
    }
    szName[iLength > 0 ? iLength : 0] = 0;
    return 0;
}

uint32_t HzPackStream::ReadString(wchar_t* szName)
{
    const int iLength = getLength();
    if (iLength > 0)
    {
        get(szName, iLength * sizeof(wchar_t));
    }
    szName[iLength > 0 ? iLength : 0] = 0;
    return 0;
}

uint32_t HzPackStream::ReadString(std::string& szName)
{
    const int iLength = getLength();
    if (iLength <= 0)
    {
        szName.clear();
    }
    else
    {
        szName.resize(iLength);
        get(&szName[0], iLength);
    }
    return 0;
}

uint32_t HzPackStream::ReadString(std::wstring& szName)
{
    const int iLength = getLength();
    if (iLength <= 0)
    {
        szName.clear();
    }
    else
    {
        szName.resize(iLength);
        get(&szName[0], iLength * sizeof(wchar_t));
    }
    return 0;
}

uint32_t HzPackStream::ReadString(int count, std::string values[])
{
    for (int iString = 0; iString < count; iString++)
    {
        ReadString(values[iString]);
    }
    return 0;
}

uint32_t HzPackStream::ReadString(int count, std::wstring values[])
{
    for (int iString = 0; iString < count; iString++)
    {
        ReadString(values[iString]);
    }
    return 0;
}

char* HzPackStream::ReadString()
{
    const int iLength = getLength();
    if (iLength < 0)
    {
        return NULL;
    }
    char* szName = new char[iLength + 1];
    if (iLength > 0)
    {
        get(szName, iLength);
    }
    szName[iLength] = 0;
    return szName;
}

wchar_t* HzPackStream::ReadWideString()
{
    const int iLength = getLength();
    if (iLength < 0)
    {
        return NULL;
    }
    wchar_t* szName = new wchar_t[iLength + 1];
    if (iLength > 0)
    {
        get(szName, iLength * sizeof(wchar_t));
    }
    szName[iLength] = 0;
    return szName;
}

''' + scalar_rw() + '''

HzPackedWrite::HzPackedWrite(CvTaggedSaveFormatWrapper& wrapper, FDataStreamBase* pReal)
    : m_wrapper(wrapper)
    , m_pReal(pReal)
    , m_pPack(NULL)
{
    if (wrapper.isUsingTaggedFormat())
    {
        wrapper.AttachToStream(pReal);
        WRAPPER_WRITE_DECORATED(wrapper, "HzPack", (int)1, "iPacked");
        m_pPack = new HzPackStream(pReal, true);
        wrapper.AttachToStream(m_pPack);
    }
}

HzPackedWrite::~HzPackedWrite()
{
    if (m_pPack != NULL)
    {
        if (!std::uncaught_exception())
        {
            m_pPack->finishWrite();
        }
        m_wrapper.AttachToStream(m_pReal);
        delete m_pPack;
    }
}

HzPackedRead::HzPackedRead(CvTaggedSaveFormatWrapper& wrapper, FDataStreamBase* pReal)
    : m_wrapper(wrapper)
    , m_pReal(pReal)
    , m_pPack(NULL)
{
    if (wrapper.isUsingTaggedFormat())
    {
        // a save of an older DLL has no such element: iPacked stays 0 and the object is read from the real stream
        wrapper.AttachToStream(pReal);
        int iPacked = 0;
        WRAPPER_READ_DECORATED(wrapper, "HzPack", &iPacked, "iPacked");
        if (iPacked == 1)
        {
            m_pPack = new HzPackStream(pReal, false);
            wrapper.AttachToStream(m_pPack);
        }
        else if (iPacked != 0)
        {
            hzPackFail("This save was made by a newer version of the game DLL (unknown packing).");
        }
    }
}

HzPackedRead::~HzPackedRead()
{
    if (m_pPack != NULL)
    {
        if (!std::uncaught_exception())
        {
            m_pPack->finishRead();
        }
        m_wrapper.AttachToStream(m_pReal);
        delete m_pPack;
    }
}
''')

UNIT_GETTERS = ['getExtraUnitCombatModifier', 'getExtraFlankingStrengthbyUnitCombatType', 'getExtraWithdrawVSUnitCombatType',
                'getExtraRepelVSUnitCombatType', 'getExtraKnockbackVSUnitCombatType', 'getExtraPunctureVSUnitCombatType',
                'getExtraArmorVSUnitCombatType', 'getExtraDodgeVSUnitCombatType', 'getExtraPrecisionVSUnitCombatType',
                'getExtraCriticalVSUnitCombatType', 'getExtraRoundStunVSUnitCombatType', 'isHasUnitCombat',
                'getExtraPursuitVSUnitCombatType', 'getHealAsDamage']

UNIT_SETUP = tabs('''
    // ''' + TAG + ''': the loops below ask for every unit combat class; a class the unit has no entry for
    // answers 0 / false at once - except under a commander, whose values the getters add (kept as it was)
    static std::vector<char> s_abHzKeyedCombat;
    s_abHzKeyedCombat.assign(GC.getNumUnitCombatInfos() + 1, (char)(getCommander() != NULL ? 1 : 0));
    for (std::map<UnitCombatTypes, UnitCombatKeyedInfo>::const_iterator itKeyed = m_unitCombatKeyedInfo.begin(); itKeyed != m_unitCombatKeyedInfo.end(); ++itKeyed)
    {
        if ((int)itKeyed->first >= 0 && (int)itKeyed->first < GC.getNumUnitCombatInfos())
        {
            s_abHzKeyedCombat[(int)itKeyed->first] = 1;
        }
    }
    const char* pabHzKeyedCombat = &s_abHzKeyedCombat[0];
''')


def hook(lines, func_head, kind):
    """Insert the guard after the first 'wrapper.AttachToStream(pStream);' of a function."""
    hits = [k for k, l in enumerate(lines) if l.startswith(func_head)]
    if len(hits) != 1:
        return 'function head found %d times' % len(hits), lines
    for k in range(hits[0], hits[0] + 12):
        if lines[k].strip() == 'wrapper.AttachToStream(pStream);':
            ind = lines[k][:len(lines[k]) - len(lines[k].lstrip())]
            new = [ind + '// %s: this object goes through the packed memory stream' % TAG,
                   ind + '%s hzPack(wrapper, pStream);' % kind,
                   ind + 'pStream = hzPack.stream();']
            return 'applied', lines[:k + 1] + new + lines[k + 1:]
    return 'AttachToStream not found in the function', lines


def main():
    src = os.path.normpath(os.path.join(HERE, 'c2c', 'Sources'))
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    bad = 0
    out = {}

    def load(path):
        if path not in out:
            raw = io.open(os.path.join(src, path), encoding='latin-1', newline='').read()
            nl = '\r\n' if '\r\n' in raw else '\n'
            out[path] = [raw.split(nl), nl, False]
        return out[path]

    def report(status, name):
        if status == 'applied':
            print(('applicable      : ' if CHECK else 'applied         : ') + name)
            return 0
        if status == 'already':
            print('applied already : ' + name)
            return 0
        print('!!! NOT APPLICABLE (%s): %s' % (status, name))
        return 1

    # 1. the new header
    hpath = os.path.join(src, 'HzPackStream.h')
    if os.path.isfile(hpath) and io.open(hpath, encoding='latin-1', newline='').read().replace('\r\n', '\n') == HEADER:
        print('applied already : HzPackStream.h')
    else:
        print(('applicable      : ' if CHECK else 'applied         : ') + 'HzPackStream.h (new file)')
        if not CHECK:
            io.open(hpath, 'w', encoding='latin-1', newline='').write(HEADER.replace('\n', '\r\n'))

    # 2. the implementation, at the end of FDataIOStream.cpp
    rec = load('FDataIOStream.cpp')
    if any(TAG in l for l in rec[0]):
        bad += report('already', 'FDataIOStream.cpp: HzPackStream implementation')
    else:
        rec[0] = rec[0] + IMPL.split('\n')
        rec[2] = True
        bad += report('applied', 'FDataIOStream.cpp: HzPackStream implementation')

    # 3. the six hooks
    for path, cls in (('CvPlayerAI.cpp', 'CvPlayerAI'), ('CvTeamAI.cpp', 'CvTeamAI'), ('CvMap.cpp', 'CvMap')):
        rec = load(path)
        if any('#include "HzPackStream.h"' in l for l in rec[0]):
            bad += report('already', '%s: include + hooks' % path)
            continue
        inc = [k for k, l in enumerate(rec[0]) if l.strip() == '#include "CvGameCoreDLL.h"']
        if len(inc) != 1:
            bad += report('#include "CvGameCoreDLL.h" found %d times' % len(inc), path)
            continue
        lines = rec[0][:inc[0] + 1] + ['#include "HzPackStream.h" // ' + TAG] + rec[0][inc[0] + 1:]
        ok = True
        for fn, kind in (('write', 'HzPackedWrite'), ('read', 'HzPackedRead')):
            status, lines = hook(lines, 'void %s::%s(FDataStreamBase* pStream)' % (cls, fn), kind)
            bad += report(status, '%s: %s::%s' % (path, cls, fn))
            ok = ok and status == 'applied'
        if ok:
            rec[0] = lines
            rec[2] = True

    # 4. CvUnit::write
    rec = load('CvUnit.cpp')
    lines = rec[0]
    if any('pabHzKeyedCombat' in l for l in lines):
        bad += report('already', 'CvUnit.cpp: CvUnit::write loops')
    else:
        head = [k for k, l in enumerate(lines) if l.startswith('void CvUnit::write(FDataStreamBase* pStream)')]
        if len(head) != 1:
            bad += report('CvUnit::write found %d times' % len(head), 'CvUnit.cpp')
        else:
            start = head[0]
            end = start
            while not lines[end].startswith('}'):
                end += 1
            first = None
            n = 0
            new = list(lines)
            for k in range(start, end):
                l = new[k]
                if 'GC.getNumUnitCombatInfos(); iI++)' in l and l.strip().startswith('for ('):
                    body = ' '.join(new[k + 1:k + 4])
                    if any((g + '((UnitCombatTypes)iI)') in body for g in UNIT_GETTERS) and new[k + 1].strip() == '{':
                        new[k] = l.rstrip() + ' if (pabHzKeyedCombat[iI])'
                        n += 1
                        if first is None:
                            first = k
            if n != 14:
                bad += report('%d loops found, 14 expected' % n, 'CvUnit.cpp: CvUnit::write loops')
            else:
                obj = [k for k in range(start, first) if new[k].strip() == 'WRAPPER_WRITE_OBJECT_START(wrapper);']
                if len(obj) != 1:
                    bad += report('object start not found', 'CvUnit.cpp: CvUnit::write')
                else:
                    new = new[:obj[0] + 1] + UNIT_SETUP.split('\n') + new[obj[0] + 1:]
                    rec[0] = new
                    rec[2] = True
                    bad += report('applied', 'CvUnit.cpp: CvUnit::write, 14 loops')

    if bad:
        raise SystemExit('%d patch(es) not applicable - source files not written' % bad)
    if not CHECK:
        for path, (lines, nl, changed) in out.items():
            if changed:
                io.open(os.path.join(src, path), 'w', encoding='latin-1', newline='').write(nl.join(lines))
                print('written         : ' + path)


if __name__ == '__main__':
    main()
