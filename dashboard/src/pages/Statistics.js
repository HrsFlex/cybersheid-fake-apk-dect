import React, { useState } from 'react';
import { useQuery } from 'react-query';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  Paper,
  Tabs,
  Tab,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  CircularProgress,
  Alert,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
} from '@mui/material';
import {
  TrendingUp,
  Security,
  Warning,
  Assessment,
  Timeline,
  PieChart as PieChartIcon,
  BarChart as BarChartIcon,
  BugReport,
  Shield,
  Speed,
} from '@mui/icons-material';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  ComposedChart,
  Treemap,
} from 'recharts';
import { motion } from 'framer-motion';
import CountUp from 'react-countup';
import axios from 'axios';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D', '#FFC658'];

const Statistics = () => {
  const [tabValue, setTabValue] = useState(0);
  const [timeRange, setTimeRange] = useState('7d');

  const { data: statsData, isLoading } = useQuery(
    ['statistics'],
    async () => {
      const response = await axios.get('/statistics');
      return response.data;
    },
    {
      refetchInterval: 30000,
    }
  );

  // Mock data for advanced visualizations
  const detectionTrendData = [
    { date: '2024-01-01', malicious: 12, benign: 145, total: 157 },
    { date: '2024-01-02', malicious: 19, benign: 180, total: 199 },
    { date: '2024-01-03', malicious: 15, benign: 165, total: 180 },
    { date: '2024-01-04', malicious: 25, benign: 200, total: 225 },
    { date: '2024-01-05', malicious: 22, benign: 195, total: 217 },
    { date: '2024-01-06', malicious: 18, benign: 170, total: 188 },
    { date: '2024-01-07', malicious: 24, benign: 210, total: 234 },
  ];

  const malwareFamilyData = [
    { name: 'Banking Trojans', value: 45, count: 89 },
    { name: 'Phishing Apps', value: 25, count: 52 },
    { name: 'Credential Harvesters', value: 20, count: 38 },
    { name: 'Transaction Manipulators', value: 10, count: 21 },
  ];

  const riskDistributionData = [
    { risk: 'Critical', count: 23, percentage: 15 },
    { risk: 'High', count: 45, percentage: 28 },
    { risk: 'Medium', count: 67, percentage: 42 },
    { risk: 'Low', count: 24, percentage: 15 },
  ];

  const performanceMetrics = [
    { metric: 'Static Analysis', avgTime: 2.3, accuracy: 94.5 },
    { metric: 'Dynamic Analysis', avgTime: 312, accuracy: 96.2 },
    { metric: 'ML Classification', avgTime: 0.8, accuracy: 97.8 },
  ];

  const topThreatsData = [
    { name: 'FakeBank.A', detections: 34, severity: 'Critical' },
    { name: 'PhishApp.B', detections: 28, severity: 'High' },
    { name: 'TrojanSMS.C', detections: 22, severity: 'High' },
    { name: 'Adware.D', detections: 18, severity: 'Medium' },
    { name: 'Spyware.E', detections: 15, severity: 'Critical' },
  ];

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const StatCard = ({ title, value, icon, color, subtitle, change }) => (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <Card sx={{ background: `linear-gradient(135deg, ${color}15, ${color}05)` }}>
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <Box>
              <Typography variant="h3" fontWeight="bold" color={color}>
                <CountUp end={value} duration={2} />
                {typeof value === 'number' && value < 1 ? '%' : ''}
              </Typography>
              <Typography variant="body1" color="text.secondary">
                {title}
              </Typography>
              {subtitle && (
                <Typography variant="body2" color="text.secondary">
                  {subtitle}
                </Typography>
              )}
            </Box>
            <Box
              sx={{
                backgroundColor: color,
                borderRadius: '50%',
                p: 2,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              {React.cloneElement(icon, { sx: { color: 'white', fontSize: 32 } })}
            </Box>
          </Box>
          {change && (
            <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
              <TrendingUp sx={{ fontSize: 16, color: change > 0 ? 'success.main' : 'error.main', mr: 0.5 }} />
              <Typography variant="caption" color={change > 0 ? 'success.main' : 'error.main'}>
                {change > 0 ? '+' : ''}{change}% from last period
              </Typography>
            </Box>
          )}
        </CardContent>
      </Card>
    </motion.div>
  );

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '50vh' }}>
        <CircularProgress size={60} />
        <Typography variant="h6" sx={{ ml: 2 }}>
          Loading statistics...
        </Typography>
      </Box>
    );
  }

  return (
    <Box>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" gutterBottom>
          Threat Intelligence & Statistics
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Comprehensive analysis of threat landscape and system performance
        </Typography>
      </Box>

      {/* Key Metrics */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Detection Rate"
            value={statsData?.detection_rate || 7.1}
            icon={<Security />}
            color="#d32f2f"
            subtitle="Malicious apps detected"
            change={-2.3}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Accuracy Rate"
            value={95.2}
            icon={<Assessment />}
            color="#2e7d32"
            subtitle="Overall system accuracy"
            change={1.8}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Avg Analysis Time"
            value={2.8}
            icon={<Speed />}
            color="#1976d2"
            subtitle="Minutes per analysis"
            change={-12.5}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Active Threats"
            value={23}
            icon={<Warning />}
            color="#ff9800"
            subtitle="Currently monitored"
            change={8.7}
          />
        </Grid>
      </Grid>

      {/* Time Range Selector */}
      <Box sx={{ mb: 3 }}>
        <FormControl sx={{ minWidth: 200 }}>
          <InputLabel>Time Range</InputLabel>
          <Select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            label="Time Range"
          >
            <MenuItem value="24h">Last 24 Hours</MenuItem>
            <MenuItem value="7d">Last 7 Days</MenuItem>
            <MenuItem value="30d">Last 30 Days</MenuItem>
            <MenuItem value="90d">Last 90 Days</MenuItem>
          </Select>
        </FormControl>
      </Box>

      {/* Charts Tabs */}
      <Paper sx={{ mb: 4 }}>
        <Tabs
          value={tabValue}
          onChange={handleTabChange}
          variant="fullWidth"
          sx={{ borderBottom: 1, borderColor: 'divider' }}
        >
          <Tab icon={<Timeline />} label="Detection Trends" />
          <Tab icon={<PieChartIcon />} label="Threat Distribution" />
          <Tab icon={<BarChartIcon />} label="Performance Metrics" />
          <Tab icon={<BugReport />} label="Top Threats" />
        </Tabs>

        <Box sx={{ p: 3 }}>
          {/* Detection Trends Tab */}
          {tabValue === 0 && (
            <Box>
              <Typography variant="h6" gutterBottom>
                Detection Trends Over Time
              </Typography>
              <ResponsiveContainer width="100%" height={400}>
                <ComposedChart data={detectionTrendData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Area
                    type="monotone"
                    dataKey="total"
                    fill="#8884d8"
                    fillOpacity={0.3}
                    stroke="#8884d8"
                    name="Total Analyses"
                  />
                  <Bar dataKey="malicious" fill="#f44336" name="Malicious Detected" />
                  <Line type="monotone" dataKey="benign" stroke="#4caf50" name="Benign Apps" />
                </ComposedChart>
              </ResponsiveContainer>
            </Box>
          )}

          {/* Threat Distribution Tab */}
          {tabValue === 1 && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Typography variant="h6" gutterBottom>
                  Malware Family Distribution
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={malwareFamilyData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percentage }) => `${name} ${percentage}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {malwareFamilyData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </Grid>
              <Grid item xs={12} md={6}>
                <Typography variant="h6" gutterBottom>
                  Risk Level Distribution
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={riskDistributionData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="risk" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="count" fill="#8884d8" />
                  </BarChart>
                </ResponsiveContainer>
              </Grid>
            </Grid>
          )}

          {/* Performance Metrics Tab */}
          {tabValue === 2 && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={8}>
                <Typography variant="h6" gutterBottom>
                  Analysis Performance Metrics
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={performanceMetrics}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="metric" />
                    <YAxis yAxisId="left" />
                    <YAxis yAxisId="right" orientation="right" />
                    <Tooltip />
                    <Legend />
                    <Bar yAxisId="left" dataKey="avgTime" fill="#8884d8" name="Avg Time (s)" />
                    <Bar yAxisId="right" dataKey="accuracy" fill="#82ca9d" name="Accuracy (%)" />
                  </BarChart>
                </ResponsiveContainer>
              </Grid>
              <Grid item xs={12} md={4}>
                <Typography variant="h6" gutterBottom>
                  System Health
                </Typography>
                <List>
                  <ListItem>
                    <ListItemIcon>
                      <Shield color="success" />
                    </ListItemIcon>
                    <ListItemText
                      primary="ML Model Status"
                      secondary="Healthy - 99.2% uptime"
                    />
                  </ListItem>
                  <ListItem>
                    <ListItemIcon>
                      <Speed color="primary" />
                    </ListItemIcon>
                    <ListItemText
                      primary="Processing Queue"
                      secondary="3 items pending"
                    />
                  </ListItem>
                  <ListItem>
                    <ListItemIcon>
                      <Assessment color="warning" />
                    </ListItemIcon>
                    <ListItemText
                      primary="Database Load"
                      secondary="78% capacity"
                    />
                  </ListItem>
                </List>
              </Grid>
            </Grid>
          )}

          {/* Top Threats Tab */}
          {tabValue === 3 && (
            <Box>
              <Typography variant="h6" gutterBottom>
                Most Detected Threats (Last 30 Days)
              </Typography>
              <Grid container spacing={3}>
                <Grid item xs={12} md={8}>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={topThreatsData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="detections" fill="#8884d8" />
                    </BarChart>
                  </ResponsiveContainer>
                </Grid>
                <Grid item xs={12} md={4}>
                  <List>
                    {topThreatsData.map((threat, index) => (
                      <React.Fragment key={threat.name}>
                        <ListItem>
                          <ListItemIcon>
                            <BugReport
                              color={
                                threat.severity === 'Critical' ? 'error' :
                                threat.severity === 'High' ? 'warning' : 'primary'
                              }
                            />
                          </ListItemIcon>
                          <ListItemText
                            primary={threat.name}
                            secondary={`${threat.detections} detections - ${threat.severity}`}
                          />
                        </ListItem>
                        {index < topThreatsData.length - 1 && <Divider />}
                      </React.Fragment>
                    ))}
                  </List>
                </Grid>
              </Grid>
            </Box>
          )}
        </Box>
      </Paper>
    </Box>
  );
};

export default Statistics;
