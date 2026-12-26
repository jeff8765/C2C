// A small byte-oriented LZ packer in the LZ4 block layout: sequences of
//   token (high nibble: literal count, low nibble: match length - 4; 15 = more length bytes follow, each added, 255 = go on)
//   literals, then a 2-byte little-endian match offset (1..65535) and the extra match length bytes;
// the last sequence holds literals only.  Greedy, one 64K-entry hash table, no dependencies.
// hzLzPack needs room for iBytes + iBytes / 255 + 16 bytes.  hzLzUnpack checks every length against both buffers.
namespace
{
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
			const uint8_t* const mflimit = iend - 12;	// no match starts after this
			const uint8_t* const matchlimit = iend - 5;	// a match never covers the last 5 bytes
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
				break;	// the last sequence has no match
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
				for (size_t i = 0; i < iMatch; i++)	// overlapping: byte by byte
				{
					op[i] = mp[i];
				}
			}
			op += iMatch;
		}
		return op == oend;
	}
}
