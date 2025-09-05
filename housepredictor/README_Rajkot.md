# 🏠 Rajkot House Price Predictor

A specialized AI-powered house price prediction application focused on the Rajkot, Gujarat housing market with integrated broker management system.

## 🌟 New Rajkot-Specific Features

### 🏠 **Rajkot Housing Market Focus**
- **16 Prime Locations**: Kalawad Road, University Road, Gondal Road, Morbi Road, and more
- **Local Market Insights**: Area-specific descriptions and highlights
- **INR Currency**: All prices displayed in Indian Rupees with proper formatting (₹X.XX L/Cr)
- **Realistic Property Sizes**: 400-4000 sq.ft. range suitable for Rajkot market

### 🤝 **Integrated Broker Management**
- **Broker Profiles**: Name, contact, email, agency, experience, commission%
- **Specialization Areas**: Brokers specialized in specific Rajkot locations
- **Smart Recommendations**: AI suggests best broker based on property location and price
- **Broker Directory**: Complete list with ratings and contact details
- **Add New Brokers**: Easy form to add new broker profiles

### 📊 **Enhanced Property Features**
- **Rajkot Amenities**: Parking, Security, Lift, Garden, Gym, Swimming Pool, etc.
- **Property Age**: 0-50 years with depreciation calculations
- **Location Insights**: Detailed information about each Rajkot area
- **Price Categories**: Budget, Affordable, Mid-range, Premium, Luxury (INR-based)

## 🚀 **Quick Start Guide**

### **Step 1: Install Dependencies**
\`\`\`bash
pip install -r requirements_rajkot.txt
\`\`\`

### **Step 2: Train Rajkot Model**
\`\`\`bash
python scripts/train_rajkot_model.py
\`\`\`

### **Step 3: Run Rajkot Application**
\`\`\`bash
streamlit run rajkot_app.py
\`\`\`

### **Step 4: Login and Explore**
- Use demo credentials: `demo` / `demo123`
- Navigate between "Price Prediction" and "Brokers" tabs
- Get property predictions with broker recommendations

## 🏢 **Broker Management System**

### **Default Brokers Included:**
1. **Amit Patel** - Rajkot Prime Properties
   - Experience: 8 years | Commission: 2.0%
   - Specializes: Kalawad Road, University Road, Gondal Road
   - Rating: 4.5⭐ | Contact: +91 9876543210

2. **Priya Shah** - Gujarat Estates
   - Experience: 12 years | Commission: 1.8%
   - Specializes: Kotecha Chowk, Raiya Road, Yagnik Road
   - Rating: 4.7⭐ | Contact: +91 9876543211

3. **Rajesh Joshi** - Saurashtra Realty Solutions
   - Experience: 6 years | Commission: 2.2%
   - Specializes: Mavdi, Bhaktinagar, Patel Colony
   - Rating: 4.3⭐ | Contact: +91 9876543212

4. **Neha Mehta** - Rajkot Homes & Properties
   - Experience: 10 years | Commission: 1.9%
   - Specializes: Rajkot-Ahmedabad Highway, Morbi Road, Jamnagar Road
   - Rating: 4.6⭐ | Contact: +91 9876543213

5. **Kiran Vyas** - Premium Properties Rajkot
   - Experience: 15 years | Commission: 1.5%
   - Specializes: University Road, Kalawad Road, Sadhuvasvani Road
   - Rating: 4.8⭐ | Contact: +91 9876543214

### **Broker Features:**
- **Smart Matching**: Automatically recommends brokers based on property location
- **Experience-Based Filtering**: Filter brokers by years of experience
- **Commission Comparison**: Compare commission rates across brokers
- **Rating System**: 5-star rating system for broker performance
- **Contact Integration**: Direct contact details for immediate connection

## 📍 **Rajkot Locations Covered**

### **Prime Areas:**
- **Kalawad Road**: Commercial hub with excellent connectivity
- **University Road**: Educational area with modern amenities
- **Kotecha Chowk**: Premium central business district
- **Raiya Road**: Well-established residential area

### **Developing Areas:**
- **Gondal Road**: Growing infrastructure, good investment potential
- **Mavdi**: Affordable housing options
- **Bhaktinagar**: Peaceful residential locality
- **Patel Colony**: Family-friendly neighborhood

### **Highway Locations:**
- **Rajkot-Ahmedabad Highway**: Strategic location for connectivity
- **Morbi Road**: Industrial and residential mix
- **Jamnagar Road**: Emerging residential area
- **Kuvadva Road**: Developing suburban area

## 💰 **Rajkot Price Ranges (2024)**

| Category | Price Range | Typical Areas |
|----------|-------------|---------------|
| **Budget** | ₹5L - ₹15L | Mavdi, Bhaktinagar |
| **Affordable** | ₹15L - ₹30L | Gondal Road, Patel Colony |
| **Mid-range** | ₹30L - ₹50L | Raiya Road, Kuvadva Road |
| **Premium** | ₹50L - ₹1Cr | University Road, Kalawad Road |
| **Luxury** | ₹1Cr+ | Kotecha Chowk, Premium locations |

## 🎯 **How to Use the Application**

### **For Property Prediction:**
1. **Login** with your credentials
2. **Load Rajkot Model** from sidebar
3. **Enter Property Details**:
   - Select Rajkot location
   - Input house size (sq.ft.)
   - Choose bedrooms/bathrooms
   - Set property age
   - Select amenities
4. **Get Prediction** with broker recommendation
5. **View Analysis** including location insights

### **For Broker Management:**
1. **Navigate to Brokers Tab**
2. **View All Brokers** with filtering options
3. **Add New Broker** using the form
4. **Filter by Experience** and commission rates
5. **Contact Recommended Brokers** directly

## 🔧 **Technical Specifications**

### **Model Performance:**
- **Training Data**: 3,000 Rajkot property samples
- **Accuracy**: ~95% R² Score
- **Features**: 6 key factors (Size, Location, Bedrooms, Bathrooms, Age, Amenities)
- **Currency**: Indian Rupees (₹)
- **Update Frequency**: Model can be retrained with new data

### **Data Sources:**
- **Synthetic Dataset**: Based on real Rajkot market trends
- **Location Data**: 16 verified Rajkot areas
- **Broker Database**: JSON-based storage system
- **User Management**: Secure authentication system

## 🚀 **Deployment Options**

### **Local Development:**
\`\`\`bash
# Clone the project
git clone <repository-url>
cd rajkot-house-predictor

# Install dependencies
pip install -r requirements_rajkot.txt

# Train model
python scripts/train_rajkot_model.py

# Run application
streamlit run rajkot_app.py
\`\`\`

### **Docker Deployment:**
\`\`\`bash
# Build Docker image
docker build -t rajkot-predictor .

# Run container
docker run -p 8501:8501 rajkot-predictor
\`\`\`

### **Cloud Deployment:**
- **Streamlit Cloud**: Direct deployment from GitHub
- **Heroku**: Container-based deployment
- **AWS/GCP**: Scalable cloud hosting options

## 📱 **User Interface Features**

### **Responsive Design:**
- **Mobile-Friendly**: Works on all device sizes
- **Rajkot Theme**: Orange and saffron color scheme
- **Intuitive Navigation**: Tab-based interface
- **Real-time Updates**: Instant predictions and broker matching

### **Interactive Elements:**
- **Location Insights**: Hover information for areas
- **Broker Cards**: Professional broker profiles
- **Price Visualization**: Charts and graphs
- **Export Options**: CSV download for predictions

## 🔒 **Security & Privacy**

### **User Authentication:**
- **Secure Login**: SHA-256 password hashing
- **Session Management**: Secure user sessions
- **Data Privacy**: User data stored locally
- **Access Control**: Role-based permissions

### **Data Protection:**
- **Input Validation**: Comprehensive data validation
- **Error Handling**: Graceful error management
- **Logging**: Detailed application logs
- **Backup**: JSON-based data backup system

## 📈 **Future Enhancements**

### **Planned Features:**
- **Real Market Data**: Integration with actual property listings
- **Price Trends**: Historical price analysis
- **Mortgage Calculator**: EMI and loan calculations
- **Property Images**: Visual property galleries
- **Mobile App**: Native mobile application
- **API Integration**: RESTful API for third-party access

### **Advanced Analytics:**
- **Market Predictions**: Future price forecasting
- **Investment Analysis**: ROI calculations
- **Comparative Analysis**: Property comparison tools
- **Heat Maps**: Location-based price visualization

## 🤝 **Contributing**

### **How to Contribute:**
1. **Fork the Repository**
2. **Create Feature Branch**
3. **Add Rajkot-Specific Features**
4. **Test with Local Data**
5. **Submit Pull Request**

### **Areas for Contribution:**
- **New Locations**: Add more Rajkot areas
- **Broker Profiles**: Expand broker database
- **UI Improvements**: Enhance user interface
- **Model Optimization**: Improve prediction accuracy
- **Documentation**: Update guides and tutorials

## 📞 **Support & Contact**

### **Technical Support:**
- **Email**: support@rajkotpredictor.com
- **Documentation**: Comprehensive README files
- **Issue Tracking**: GitHub issues for bug reports
- **Community**: User forums and discussions

### **Business Inquiries:**
- **Partnerships**: Broker network expansion
- **Custom Development**: Tailored solutions
- **Data Licensing**: Market data partnerships
- **Training**: Model customization services

---

**🏠 Ready to explore Rajkot's real estate market with AI-powered predictions and expert broker connections! 🎉**
