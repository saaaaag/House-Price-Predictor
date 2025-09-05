import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import streamlit as st

class BrokerManager:
    """Manage real estate brokers for Rajkot market"""
    
    def __init__(self, brokers_file="rajkot_brokers.json"):
        self.brokers_file = brokers_file
        self.init_broker_storage()
    
    def init_broker_storage(self):
        """Initialize broker storage with default Rajkot brokers"""
        if not os.path.exists(self.brokers_file):
            default_brokers = {
                "BR001": {
                    "name": "Amit Patel",
                    "contact": "+91 9876543210",
                    "email": "amit.patel@rajkotrealty.com",
                    "agency": "Rajkot Prime Properties",
                    "experience": 8,
                    "commission": 2.0,
                    "specialization": ["Kalawad Road", "University Road", "Gondal Road"],
                    "rating": 4.5,
                    "deals_completed": 150,
                    "created_date": datetime.now().isoformat(),
                    "active": True
                },
                "BR002": {
                    "name": "Priya Shah",
                    "contact": "+91 9876543211",
                    "email": "priya.shah@gujaratestates.com",
                    "agency": "Gujarat Estates",
                    "experience": 12,
                    "commission": 1.8,
                    "specialization": ["Kotecha Chowk", "Raiya Road", "Yagnik Road"],
                    "rating": 4.7,
                    "deals_completed": 220,
                    "created_date": datetime.now().isoformat(),
                    "active": True
                },
                "BR003": {
                    "name": "Rajesh Joshi",
                    "contact": "+91 9876543212",
                    "email": "rajesh.joshi@saurashtrarealty.com",
                    "agency": "Saurashtra Realty Solutions",
                    "experience": 6,
                    "commission": 2.2,
                    "specialization": ["Mavdi", "Bhaktinagar", "Patel Colony"],
                    "rating": 4.3,
                    "deals_completed": 95,
                    "created_date": datetime.now().isoformat(),
                    "active": True
                },
                "BR004": {
                    "name": "Neha Mehta",
                    "contact": "+91 9876543213",
                    "email": "neha.mehta@rajkothomes.com",
                    "agency": "Rajkot Homes & Properties",
                    "experience": 10,
                    "commission": 1.9,
                    "specialization": ["Rajkot-Ahmedabad Highway", "Morbi Road", "Jamnagar Road"],
                    "rating": 4.6,
                    "deals_completed": 180,
                    "created_date": datetime.now().isoformat(),
                    "active": True
                },
                "BR005": {
                    "name": "Kiran Vyas",
                    "contact": "+91 9876543214",
                    "email": "kiran.vyas@premiumproperties.com",
                    "agency": "Premium Properties Rajkot",
                    "experience": 15,
                    "commission": 1.5,
                    "specialization": ["University Road", "Kalawad Road", "Sadhuvasvani Road"],
                    "rating": 4.8,
                    "deals_completed": 300,
                    "created_date": datetime.now().isoformat(),
                    "active": True
                }
            }
            self.save_brokers(default_brokers)
    
    def load_brokers(self) -> Dict:
        """Load brokers from JSON file"""
        try:
            with open(self.brokers_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_brokers(self, brokers: Dict):
        """Save brokers to JSON file"""
        with open(self.brokers_file, 'w') as f:
            json.dump(brokers, f, indent=2)
    
    def add_broker(self, broker_data: Dict) -> Tuple[bool, str]:
        """Add a new broker"""
        brokers = self.load_brokers()
        
        # Generate broker ID
        broker_id = f"BR{len(brokers) + 1:03d}"
        
        # Validate required fields
        required_fields = ['name', 'contact', 'email', 'agency', 'experience', 'commission']
        for field in required_fields:
            if field not in broker_data or not broker_data[field]:
                return False, f"Missing required field: {field}"
        
        # Validate data types
        try:
            broker_data['experience'] = int(broker_data['experience'])
            broker_data['commission'] = float(broker_data['commission'])
        except ValueError:
            return False, "Invalid data type for experience or commission"
        
        # Add metadata
        broker_data['created_date'] = datetime.now().isoformat()
        broker_data['active'] = True
        broker_data['deals_completed'] = 0
        broker_data['rating'] = 4.0  # Default rating
        
        # Save broker
        brokers[broker_id] = broker_data
        self.save_brokers(brokers)
        
        return True, f"Broker added successfully with ID: {broker_id}"
    
    def get_all_brokers(self) -> Dict:
        """Get all active brokers"""
        brokers = self.load_brokers()
        return {k: v for k, v in brokers.items() if v.get('active', True)}
    
    def get_broker_by_id(self, broker_id: str) -> Optional[Dict]:
        """Get broker by ID"""
        brokers = self.load_brokers()
        return brokers.get(broker_id)
    
    def recommend_broker(self, location: str, price_range: str = None) -> Optional[Dict]:
        """Recommend best broker for a location"""
        brokers = self.get_all_brokers()
        
        # Find brokers specializing in the location
        location_brokers = []
        for broker_id, broker in brokers.items():
            specializations = broker.get('specialization', [])
            if location in specializations:
                location_brokers.append((broker_id, broker))
        
        if not location_brokers:
            # If no specialist found, return highest rated broker
            if brokers:
                best_broker = max(brokers.items(), key=lambda x: x[1].get('rating', 0))
                return {"id": best_broker[0], **best_broker[1]}
            return None
        
        # Sort by rating and experience
        location_brokers.sort(key=lambda x: (x[1].get('rating', 0), x[1].get('experience', 0)), reverse=True)
        
        best_broker = location_brokers[0]
        return {"id": best_broker[0], **best_broker[1]}
    
    def update_broker(self, broker_id: str, updates: Dict) -> Tuple[bool, str]:
        """Update broker information"""
        brokers = self.load_brokers()
        
        if broker_id not in brokers:
            return False, "Broker not found"
        
        # Update fields
        for key, value in updates.items():
            if key in ['experience']:
                brokers[broker_id][key] = int(value)
            elif key in ['commission', 'rating']:
                brokers[broker_id][key] = float(value)
            else:
                brokers[broker_id][key] = value
        
        self.save_brokers(brokers)
        return True, "Broker updated successfully"
    
    def deactivate_broker(self, broker_id: str) -> Tuple[bool, str]:
        """Deactivate a broker"""
        brokers = self.load_brokers()
        
        if broker_id not in brokers:
            return False, "Broker not found"
        
        brokers[broker_id]['active'] = False
        self.save_brokers(brokers)
        return True, "Broker deactivated successfully"
    
    def get_broker_stats(self) -> Dict:
        """Get broker statistics"""
        brokers = self.get_all_brokers()
        
        if not brokers:
            return {"total": 0, "avg_experience": 0, "avg_commission": 0, "avg_rating": 0}
        
        total = len(brokers)
        avg_experience = sum(b.get('experience', 0) for b in brokers.values()) / total
        avg_commission = sum(b.get('commission', 0) for b in brokers.values()) / total
        avg_rating = sum(b.get('rating', 0) for b in brokers.values()) / total
        
        return {
            "total": total,
            "avg_experience": round(avg_experience, 1),
            "avg_commission": round(avg_commission, 2),
            "avg_rating": round(avg_rating, 1)
        }

def display_broker_card(broker_id: str, broker_data: Dict):
    """Display a broker card in Streamlit"""
    with st.container():
        st.markdown(f"""
        <div style="
            border: 1px solid #ddd; 
            border-radius: 10px; 
            padding: 1rem; 
            margin: 0.5rem 0;
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        ">
            <h4 style="color: #1f77b4; margin: 0 0 0.5rem 0;">🏢 {broker_data['name']}</h4>
            <p style="margin: 0.2rem 0; color: #666;"><strong>Agency:</strong> {broker_data['agency']}</p>
            <p style="margin: 0.2rem 0; color: #666;"><strong>Experience:</strong> {broker_data['experience']} years</p>
            <p style="margin: 0.2rem 0; color: #666;"><strong>Commission:</strong> {broker_data['commission']}%</p>
            <p style="margin: 0.2rem 0; color: #666;"><strong>Rating:</strong> {'⭐' * int(broker_data.get('rating', 4))} ({broker_data.get('rating', 4.0)})</p>
            <p style="margin: 0.2rem 0; color: #666;"><strong>Contact:</strong> {broker_data['contact']}</p>
            <p style="margin: 0.2rem 0; color: #666;"><strong>Email:</strong> {broker_data['email']}</p>
            <p style="margin: 0.2rem 0; color: #666;"><strong>Specialization:</strong> {', '.join(broker_data.get('specialization', []))}</p>
        </div>
        """, unsafe_allow_html=True)

def show_add_broker_form():
    """Show form to add new broker"""
    st.subheader("➕ Add New Broker")
    
    with st.form("add_broker_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Broker Name*", placeholder="Enter full name")
            contact = st.text_input("Contact Number*", placeholder="+91 XXXXXXXXXX")
            email = st.text_input("Email*", placeholder="broker@agency.com")
            agency = st.text_input("Agency Name*", placeholder="Agency name")
        
        with col2:
            experience = st.number_input("Experience (Years)*", min_value=0, max_value=50, value=5)
            commission = st.number_input("Commission (%)*", min_value=0.0, max_value=10.0, value=2.0, step=0.1)
            
            # Rajkot locations for specialization
            rajkot_locations = [
                'Kalawad Road', 'University Road', 'Gondal Road', 'Morbi Road',
                'Rajkot-Ahmedabad Highway', 'Mavdi', 'Kotecha Chowk', 'Raiya Road',
                'Bhaktinagar', 'Kuvadva Road', 'Nana Mava Road', 'Yagnik Road',
                'Kalavad Road', 'Sadhuvasvani Road', 'Patel Colony', 'Jamnagar Road'
            ]
            
            specialization = st.multiselect(
                "Specialization Areas",
                options=rajkot_locations,
                default=rajkot_locations[:3],
                help="Select areas where the broker specializes"
            )
        
        submit_button = st.form_submit_button("🎯 Add Broker", type="primary")
        
        if submit_button:
            if not all([name, contact, email, agency]):
                st.error("❌ Please fill all required fields marked with *")
            else:
                broker_data = {
                    'name': name,
                    'contact': contact,
                    'email': email,
                    'agency': agency,
                    'experience': experience,
                    'commission': commission,
                    'specialization': specialization
                }
                
                broker_manager = BrokerManager()
                success, message = broker_manager.add_broker(broker_data)
                
                if success:
                    st.success(f"✅ {message}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
