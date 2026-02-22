from src.tools.expert_repl import run_expert_code

def main():
    print("🧪 Verifying ExpertREPL Persistent Context...")
    
    # Step 1: Define a variable
    print("\n--- Step 1: Defining variable 'x' ---")
    res1 = run_expert_code("x = 10\nprint('Defined x')")
    print(f"Result: {res1}")
    
    # Step 2: Use the variable
    print("\n--- Step 2: Using variable 'x' ---")
    res2 = run_expert_code("y = x * 2\nprint(f'y is {y}')")
    print(f"Result: {res2}")
    
    if "y is 20" in res2:
        print("\n✅ PASSED: Persistent context is working.")
    else:
        print("\n❌ FAILED: Persistent context is NOT working.")

if __name__ == "__main__":
    main()
