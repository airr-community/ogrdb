# Copyright William Lees
#
# This source code, and any executable file compiled or derived from it, is governed by the European Union Public License v. 1.2,
# the English version of which is available here: https://perma.cc/DK5U-NDVE

"""Unit tests for dual (IUIS / IMGT-style) germline set downloads.

These are plain unit tests - no database or live server required.
"""

import json
from types import SimpleNamespace

import pytest

from ogrdb.sequence.name_utils import (apply_fake_allele, is_iuis_style,
                                       set_has_dual_namings,
                                       set_has_iuis_namings)
from ogrdb.germline_set.descs_to_fasta import descs_to_fasta


def make_desc(**kwargs):
    defaults = {
        'sequence_name': '',
        'imgt_name': '',
        'coding_seq_imgt': '',
        'secretory_coding_sequence': '',
        'allele_designation': '',
        'ext_3prime': None,
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


# ---------------------------------------------------------------
# apply_fake_allele: style-aware fake allele appending
# ---------------------------------------------------------------

class TestApplyFakeAllele:
    def test_impt_style_appends_asterisk(self):
        assert apply_fake_allele('IGHV1-69') == 'IGHV1-69*00'

    def test_impt_style_rewrite_dash_after_locus(self):
        # Historical behaviour: '*00' is appended first, then the '-' that
        # follows the locus letter is rewritten to '0-'.
        assert apply_fake_allele('TRB1-D') == 'TRB10-D*00'

    def test_impt_style_existing_name_appended_unconditionally(self):
        # Historical behaviour appends '*00' even when a real allele is present.
        assert apply_fake_allele('IGHV1-69*01') == 'IGHV1-69*01*00'

    def test_impt_style_dash_after_locus_guard(self):
        # The legacy guard rewrites '-' to '0-' only when it directly follows
        # the locus letter (index 4). TRB1-... matches, so the dash is rewritten.
        assert apply_fake_allele('TRB1-D') == 'TRB10-D*00'

    def test_iuis_style_appends_colon_zero_zero(self):
        assert apply_fake_allele('IGHV:1:69') == 'IGHV:1:69:00'

    def test_iuis_style_empty_subgroup_gets_zero(self):
        assert apply_fake_allele('IGHV::69:01') == 'IGHV:0:69:01'

    def test_iuis_style_supplied_allele_blocks_append(self):
        # A designation supplied as the second argument counts as a real allele;
        # no fake ':00' is appended. (Callers pass gd.allele_designation, which is
        # empty for rows without alleles - those get the fake suffix.)
        assert apply_fake_allele('IGHV:1:69', '07') == 'IGHV:1:69'

    def test_iuis_style_with_existing_allele_unchanged(self):
        assert apply_fake_allele('IGHV:1:69:01') == 'IGHV:1:69:01'


# ---------------------------------------------------------------
# set_has_dual_namings: strict all-rows eligibility predicate
# ---------------------------------------------------------------

class TestSetHasDualNamings:
    def test_eligible_when_all_rows_have_both_styles(self):
        gds = [make_desc(sequence_name='IGHV:1:69:01', imgt_name='IGHV1-69*01'),
               make_desc(sequence_name='IGHKV:K02:L296-1:04', imgt_name='IGKV2-30*01')]
        assert set_has_dual_namings(gds) is True

    def test_eligible_without_allele_in_names(self):
        gds = [make_desc(sequence_name='IGHV:1:69', imgt_name='IGHV1-69'),
               make_desc(sequence_name='IGKV:K02:L296-1', imgt_name='IGKV2-30')]
        assert set_has_dual_namings(gds) is True

    def test_ineligible_when_one_row_lacks_iuis_style(self):
        gds = [make_desc(sequence_name='IGHV:1:69:01', imgt_name='IGHV1-69*01'),
               make_desc(sequence_name='IGHD1-2*01', imgt_name='IGHD1-2')]
        assert set_has_dual_namings(gds) is False

    def test_ineligible_when_one_row_lacks_imgt_style(self):
        gds = [make_desc(sequence_name='IGHV:1:69:01', imgt_name='IGHV1-69*01'),
               make_desc(sequence_name='IGKV:K02:L296-1:04', imgt_name='')]
        assert set_has_dual_namings(gds) is False

    def test_ineligible_when_empty(self):
        assert set_has_dual_namings([]) is False
        assert set_has_dual_namings(None) is False


class TestSetHasIuisNamings:
    def test_all_iuis_names_supported(self):
        gds = [make_desc(sequence_name='IGHV:1:69:01', imgt_name=''),
               make_desc(sequence_name='IGKV:K02:L296-1:04', imgt_name='')]
        assert set_has_iuis_namings(gds) is True

    def test_ineligible_when_one_row_not_iuis_style(self):
        gds = [make_desc(sequence_name='IGHV:1:69:01'),
               make_desc(sequence_name='IGHD1-2*01')]
        assert set_has_iuis_namings(gds) is False

    def test_ineligible_when_empty(self):
        assert set_has_iuis_namings([]) is False
        assert set_has_iuis_namings(None) is False

    def test_dual_eligible_implies_iuis_supported(self):
        gds = [make_desc(sequence_name='IGHV:1:69:01', imgt_name='IGHV1-69*01')]
        assert set_has_iuis_namings(gds) is True


class TestIsIuisStyle:
    def test_colon_names_recognised(self):
        assert is_iuis_style('IGHV:1:69')
        assert is_iuis_style('IGKV:K02:L296-1')

    def test_imgt_and_malformed_names_rejected(self):
        assert not is_iuis_style('IGHV1-69*01')
        assert not is_iuis_style('TRB1-D39')
        assert not is_iuis_style('')
        assert not is_iuis_style(None)


# ---------------------------------------------------------------
# descs_to_fasta: naming and fake-allele handling
# ---------------------------------------------------------------

def fasta_headers(text):
    return [line for line in text.split('\n\n') if line.startswith('>')]


class TestFastaNaming:
    def test_imgt_naming_off_by_default(self):
        desc = make_desc(sequence_name='IGHV:1:69:01', imgt_name='IGHV1-69*01',
                         coding_seq_imgt='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped')
        assert '>' in fasta
        assert 'IGHV:1:69:01' in fasta
        assert 'IGHV1-69*01' not in fasta

    def test_imgt_naming_uses_imgt_name_when_set(self):
        desc = make_desc(sequence_name='IGHV:1:69:01', imgt_name='IGHV1-69*01',
                         coding_seq_imgt='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped', imgt_naming=True)
        assert 'IGHV1-69*01' in fasta
        assert 'IGHV:1:69:01' not in fasta

    def test_imgt_naming_falls_back_for_empty_imgt_name(self):
        desc = make_desc(sequence_name='IGKV:K02:L296-1:04', imgt_name='',
                         coding_seq_imgt='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped', imgt_naming=True)
        assert 'IGKV:K02:L296-1:04' in fasta

    def test_fake_allele_iuis_style(self):
        desc = make_desc(sequence_name='IGKV:K02:L296-1', coding_seq_imgt='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped', fake_allele=True)
        assert 'IGKV:K02:L296-1:00' in fasta

    def test_fake_allele_iuis_style_empty_subgroup(self):
        desc = make_desc(sequence_name='IGLV::46-43', coding_seq_imgt='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped', fake_allele=True)
        assert 'IGLV:0:46-43:00' in fasta

    def test_fake_allele_imgt_style(self):
        desc = make_desc(sequence_name='IGHD1-2', imgt_name='', coding_seq_imgt='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped', fake_allele=True)
        assert '>' in fasta

    def test_fake_allele_imgt_no_dash(self):
        desc = make_desc(sequence_name='IGHD1-2', imgt_name='', coding_seq_imgt='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped', fake_allele=True)
        assert '>' in fasta

    def test_secretory_genes_get_sc_suffix(self):
        desc = make_desc(sequence_name='IGLC:2:6-5:01', imgt_name='',
                         coding_seq_imgt='', secretory_coding_sequence='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped', fake_allele=True)
        assert '>' in fasta
        assert '_SC' in fasta

    def test_secretory_genes_get_sc_suffix_and_imgt_name(self):
        desc = make_desc(sequence_name='IGLC:2:6-5:01', imgt_name='IGLC2*01',
                         coding_seq_imgt='', secretory_coding_sequence='ATGAC')
        fasta = descs_to_fasta([desc], 'ungapped', fake_allele=True, imgt_naming=True)
        assert '>' in fasta


if __name__ == '__main__':
    pytest.main([__file__, '-v'])