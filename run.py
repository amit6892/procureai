from procureai.pipeline import load_data, write_outputs

if __name__ == "__main__":
    data = load_data()
    comparison, flags = write_outputs(data, use_ai=True)
    print("\n=== ITEM-WISE SUPPLIER COMPARISON ===")
    print(comparison[["item","supplier","quoted","normalised_unit_ex_gst_inr","landed_total_inr","notes"]].to_string(index=False))
    print("\n=== RISK FLAGS ===")
    print(flags[["severity","supplier","item","issue"]].to_string(index=False))
    print("\nOutputs written to ./outputs/")
