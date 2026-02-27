from typing import Dict, Any, List

def evaluate_node(node: dict, payload: Dict[str, Any], trace: List[dict]):
    node_type = node.get("type", "condition")
    
    if node_type == "group":
        operator = node.get("operator", "AND")
        children = node.get("children", [])
        
        if not children:
            return True # Empty group passes
            
        if operator == "AND":
            for child in children:
                res = evaluate_node(child, payload, trace)
                if not res:
                    trace.append({"node": node.get("id"), "result": False, "reason": f"Child {child.get('id')} failed in AND"})
                    return False
            trace.append({"node": node.get("id"), "result": True})
            return True
            
        elif operator == "OR":
            for child in children:
                res = evaluate_node(child, payload, trace)
                if res:
                    trace.append({"node": node.get("id"), "result": True, "reason": f"Child {child.get('id')} passed in OR"})
                    return True
            trace.append({"node": node.get("id"), "result": False})
            return False
            
    elif node_type == "condition":
        field = node.get("field")
        op = node.get("operator")
        val = node.get("value")
        
        actual_val = payload.get(field)
        
        res = False
        try:
            if op == "==":
                res = str(actual_val) == str(val)
            elif op == "!=":
                res = str(actual_val) != str(val)
            elif op == ">":
                res = float(actual_val) > float(val)
            elif op == "<":
                res = float(actual_val) < float(val)
            elif op == ">=":
                res = float(actual_val) >= float(val)
            elif op == "<=":
                res = float(actual_val) <= float(val)
        except (ValueError, TypeError):
            res = False
            
        trace.append({
            "node": node.get("id"), 
            "field": field, 
            "op": op, 
            "target": val, 
            "actual": actual_val, 
            "result": res
        })
        return res
        
    return False
