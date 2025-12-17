# backend.py
def run_simulation(thickness):
    if thickness <= 0: return 0, 9999
    
    # Physics: Thicker = Heavier but Stronger
    weight = thickness * 5.0 
    stress = 1000 / thickness 
    return weight, stress

def check_is_safe(stress, max_stress=400):
    return stress < max_stress

def create_input_deck_text(thickness):
    content = f"""*** MERCEDES SIMULATION DECK ***
PART_ID: BUMPER_V1
MATERIAL: ALUMINUM_7075
THICKNESS: {thickness:.2f}
LOAD_CASE: FRONT_IMPACT
*** END OF DECK ***"""
    return content