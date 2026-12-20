import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from pipeline import (load_data, build_comparison, normalise_unit_rate)

def test_unit_conversions():
    assert normalise_unit_rate({"unit_rate":1950,"rate_basis":"per metre excl GST","metres_per_assembly":2}) == 3900
    assert normalise_unit_rate({"unit_rate":138000,"rate_basis":"per 10 pieces excl GST","pack_qty":10}) == 13800
    assert round(normalise_unit_rate({"unit_rate":14750,"rate_basis":"per unit incl GST"}),2) == 12500

def test_missing_and_risks():
    data=load_data()
    comparison, flags=build_comparison(data)
    kalinga_item3=comparison[(comparison.supplier=="Kalinga Traders")&(comparison.item==3)].iloc[0]
    assert not bool(kalinga_item3.quoted)
    assert ((flags.supplier=="Bharat Bearings and Hose Co.")&(flags.issue=="Quote validity too short")).any()
    assert ((flags.supplier=="Sunrise Engineering")&(flags.issue=="Delivery exceeds RFQ limit")).any()
    assert ((flags.supplier=="Meridian Supply Co.")&(flags.issue=="Grease grade deviation")).any()

def test_apex_item1_total():
    data=load_data()
    comparison,_=build_comparison(data)
    row=comparison[(comparison.supplier=="Apex Industrial Supplies")&(comparison.item==1)].iloc[0]
    assert row.basic_total_inr == 462000
    assert row.gst_inr == 83160
    assert row.landed_total_inr == 545160
