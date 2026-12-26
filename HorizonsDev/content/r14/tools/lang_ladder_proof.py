# -*- coding: utf-8 -*-
"""Proof of the Stage-B ladder patch (DECISIONS_R14 21) IN MEMORY: validate_r14 on ZV with validate_r11.LADDER_NAMES
having CIVIC_HZ_LANGUAGE_REVITALIZATION in the slot of the dropped, never installed CIVIC_HZ_INTERSPECIES_ACCORD
(value 56 / 57 between Plain Language 53 / 53 and Universal Translator 61 / 61). Nothing is written.

    python -B lang_ladder_proof.py
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_r14  # noqa: E402

V11 = validate_r14.V11
i = V11.LADDER_NAMES.index('CIVIC_HZ_INTERSPECIES_ACCORD')
V11.LADDER_NAMES[i] = 'CIVIC_HZ_LANGUAGE_REVITALIZATION'
print('patched in memory: LADDER_NAMES[%d] = CIVIC_HZ_LANGUAGE_REVITALIZATION, value %s' % (i, V11.LADDER_TABLE[i]))
sys.exit(validate_r14.main([os.path.join(os.path.dirname(HERE), 'staging', 'ZV')]))
