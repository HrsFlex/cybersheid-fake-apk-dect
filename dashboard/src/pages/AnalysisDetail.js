import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from 'react-query';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  Chip,
  LinearProgress,
  Alert,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Paper,
  Tabs,
  Tab,
  CircularProgress,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  ExpandMore,
  Security,
  Warning,
  CheckCircle,
  Error,
  Info,
  NetworkCheck,
  Code,
  Psychology,
  Shield,
  BugReport,
  Speed,
  Visibility,
  Download,
  Share,
  ArrowBack,
} from '@mui/icons-material';
import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
} from 'recharts';
import { motion } from 'framer-motion';
import CountUp from 'react-countup';
import axios from 'axios';

const AnalysisDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [tabValue, setTabValue] = useState(0);

  const { data: analysisData, isLoading, error } = useQuery(
    ['analysis', id],
    async () => {
      const response = await axios.get(`/analysis/${id}`);
      return response.data;
    },
    {
      enabled: !!id,
      refetchInterval: 5000,
    }
  );

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const getRiskColor = (score) => {
    if (score >= 80) return '#f44336';
    if (score >= 60) return '#ff9800';
    if (score >= 40) return '#ffeb3b';
    return '#4caf50';
  };

  const getRiskLevel = (score) => {
    if (score >= 80) return 'Critical';
    if (score >= 60) return 'High';
    if (score >= 40) return 'Medium';
    return 'Low';
  };

  const StatCard = ({ title, value, icon, color, subtitle }) => (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <Card sx={{ height: '100%', background: `linear-gradient(135deg, ${color}15, ${color}05)` }}>
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
            <Box
              sx={{
                backgroundColor: color,
                borderRadius: '50%',
                p: 1,
                mr: 2,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              {icon}
            </Box>
            <Box>
              <Typography variant="h4" component="div" fontWeight="bold">
                {typeof value === 'number' ? <CountUp end={value} duration={2} /> : value}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {title}
              </Typography>
            </Box>
          </Box>
          {subtitle && (
            <Typography variant="body2" color="text.secondary">
              {subtitle}
            </Typography>
          )}
        </CardContent>
      </Card>
    </motion.div>
  );

  const RiskScoreGauge = ({ score, title }) => {
    const data = [
      { name: 'Risk', value: score, fill: getRiskColor(score) },
      { name: 'Safe', value: 100 - score, fill: '#e0e0e0' },
    ];

    return (
      <Box sx={{ textAlign: 'center' }}>
        <Typography variant="h6" gutterBottom>
          {title}
        </Typography>
        <ResponsiveContainer width="100%" height={200}>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              startAngle={180}
              endAngle={0}
              innerRadius={60}
              outerRadius={80}
              dataKey="value"
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.fill} />
              ))}
            </Pie>
          </PieChart>
        </ResponsiveContainer>
        <Typography variant="h4" color={getRiskColor(score)} fontWeight="bold">
          <CountUp end={score} duration={2} />%
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {getRiskLevel(score)} Risk
        </Typography>
      </Box>
    );
  };

  const ThreatRadarChart = ({ staticScore, dynamicScore, mlScore }) => {
    const data = [
      { subject: 'Static Analysis', A: staticScore, fullMark: 100 },
      { subject: 'Dynamic Analysis', A: dynamicScore, fullMark: 100 },
      { subject: 'ML Classification', A: mlScore, fullMark: 100 },
      { subject: 'Permissions', A: 75, fullMark: 100 },
      { subject: 'Network Activity', A: 60, fullMark: 100 },
      { subject: 'Code Obfuscation', A: 45, fullMark: 100 },
    ];

    return (
      <ResponsiveContainer width="100%" height={400}>
        <RadarChart data={data}>
          <PolarGrid />
          <PolarAngleAxis dataKey="subject" />
          <PolarRadiusAxis angle={90} domain={[0, 100]} />
          <Radar name="Risk Score" dataKey="A" stroke="#8884d8" fill="#8884d8" fillOpacity={0.3} />
        </RadarChart>
      </ResponsiveContainer>
    );
  };

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '50vh' }}>
        <CircularProgress size={60} />
        <Typography variant="h6" sx={{ ml: 2 }}>
          Loading analysis results...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ mt: 2 }}>
        Failed to load analysis results. Please try again.
      </Alert>
    );
  }

  const analysis = analysisData?.analysis || {};
  const staticAnalysis = analysisData?.static_analysis || {};
  const dynamicAnalysis = analysisData?.dynamic_analysis || {};
  const mlResults = analysisData?.ml_results || {};

  return (
    <Box>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <IconButton onClick={() => navigate('/analyses')} sx={{ mr: 2 }}>
            <ArrowBack />
          </IconButton>
          <Typography variant="h4" gutterBottom>
            Analysis Report: {analysis.filename || id}
          </Typography>
          <Box sx={{ ml: 'auto', display: 'flex', gap: 1 }}>
            <Tooltip title="Download Report">
              <IconButton><Download /></IconButton>
            </Tooltip>
            <Tooltip title="Share Report">
              <IconButton><Share /></IconButton>
            </Tooltip>
          </Box>
        </Box>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <Chip
            label={analysis.status || 'Processing'}
            color={
              analysis.status === 'malicious' ? 'error' :
              analysis.status === 'benign' ? 'success' : 'warning'
            }
            icon={
              analysis.status === 'malicious' ? <Error /> :
              analysis.status === 'benign' ? <CheckCircle /> : <Warning />
            }
          />
          <Typography variant="body2" color="text.secondary">
            Created: {analysis.created_at ? new Date(analysis.created_at).toLocaleString() : 'Unknown'}
          </Typography>
        </Box>
      </Box>

      {/* Overview Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Static Risk Score"
            value={staticAnalysis.risk_score || 0}
            icon={<Code sx={{ color: 'white' }} />}
            color="#1976d2"
            subtitle="Code analysis result"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Dynamic Risk Score"
            value={dynamicAnalysis.risk_score || 0}
            icon={<Speed sx={{ color: 'white' }} />}
            color="#d32f2f"
            subtitle="Behavior analysis result"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="ML Confidence"
            value={Math.round((mlResults.confidence || 0) * 100)}
            icon={<Psychology sx={{ color: 'white' }} />}
            color="#2e7d32"
            subtitle="AI classification confidence"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Overall Risk"
            value={Math.round(((staticAnalysis.risk_score || 0) + (dynamicAnalysis.risk_score || 0)) / 2)}
            icon={<Security sx={{ color: 'white' }} />}
            color="#ed6c02"
            subtitle="Combined risk assessment"
          />
        </Grid>
      </Grid>

      {/* Risk Assessment Overview */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3 }}>
            <RiskScoreGauge score={staticAnalysis.risk_score || 0} title="Static Analysis Risk" />
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3 }}>
            <RiskScoreGauge score={dynamicAnalysis.risk_score || 0} title="Dynamic Analysis Risk" />
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom textAlign="center">
              Threat Assessment Radar
            </Typography>
            <ThreatRadarChart
              staticScore={staticAnalysis.risk_score || 0}
              dynamicScore={dynamicAnalysis.risk_score || 0}
              mlScore={Math.round((mlResults.confidence || 0) * 100)}
            />
          </Paper>
        </Grid>
      </Grid>

      {/* Detailed Analysis Tabs */}
      <Paper sx={{ mb: 4 }}>
        <Tabs
          value={tabValue}
          onChange={handleTabChange}
          variant="fullWidth"
          sx={{ borderBottom: 1, borderColor: 'divider' }}
        >
          <Tab icon={<Code />} label="Static Analysis" />
          <Tab icon={<Speed />} label="Dynamic Analysis" />
          <Tab icon={<Psychology />} label="ML Results" />
          <Tab icon={<NetworkCheck />} label="Network Analysis" />
        </Tabs>

        {/* Tab Content */}
        <Box sx={{ p: 3 }}>
          {tabValue === 0 && (
            <Box>
              <Typography variant="h5" gutterBottom>Static Analysis Report</Typography>
              
              {/* Permissions */}
              <Accordion defaultExpanded>
                <AccordionSummary expandIcon={<ExpandMore />}>
                  <Shield sx={{ mr: 2 }} />
                  <Typography variant="h6">Permissions Analysis</Typography>
                </AccordionSummary>
                <AccordionDetails>
                  <List>
                    {staticAnalysis.permissions && Object.entries(staticAnalysis.permissions).map(([permission, details]) => (
                      <ListItem key={permission}>
                        <ListItemIcon>
                          <Warning color={permission.includes('ADMIN') ? 'error' : 'warning'} />
                        </ListItemIcon>
                        <ListItemText
                          primary={permission}
                          secondary={Array.isArray(details) ? details.join(', ') : details}
                        />
                      </ListItem>
                    ))}
                  </List>
                </AccordionDetails>
              </Accordion>

              {/* Banking Indicators */}
              <Accordion>
                <AccordionSummary expandIcon={<ExpandMore />}>
                  <BugReport sx={{ mr: 2 }} />
                  <Typography variant="h6">Banking Malware Indicators</Typography>
                </AccordionSummary>
                <AccordionDetails>
                  {staticAnalysis.banking_indicators && (
                    <List>
                      {Object.entries(staticAnalysis.banking_indicators).map(([indicator, detected]) => (
                        <ListItem key={indicator}>
                          <ListItemIcon>
                            {detected ? <Error color="error" /> : <CheckCircle color="success" />}
                          </ListItemIcon>
                          <ListItemText
                            primary={indicator.replace(/_/g, ' ').toUpperCase()}
                            secondary={detected ? 'Detected' : 'Not detected'}
                          />
                        </ListItem>
                      ))}
                    </List>
                  )}
                </AccordionDetails>
              </Accordion>
            </Box>
          )}

          {tabValue === 1 && (
            <Box>
              <Typography variant="h5" gutterBottom>Dynamic Analysis Report</Typography>
              
              <Accordion defaultExpanded>
                <AccordionSummary expandIcon={<ExpandMore />}>
                  <Visibility sx={{ mr: 2 }} />
                  <Typography variant="h6">Behavior Analysis</Typography>
                </AccordionSummary>
                <AccordionDetails>
                  {dynamicAnalysis.behavior_analysis && (
                    <Grid container spacing={2}>
                      {Object.entries(dynamicAnalysis.behavior_analysis).map(([key, value]) => (
                        <Grid item xs={12} sm={6} key={key}>
                          <Card>
                            <CardContent>
                              <Typography variant="subtitle1" gutterBottom>
                                {key.replace(/_/g, ' ').toUpperCase()}
                              </Typography>
                              <Typography variant="body2" color="text.secondary">
                                {typeof value === 'object' ? JSON.stringify(value, null, 2) : value}
                              </Typography>
                            </CardContent>
                          </Card>
                        </Grid>
                      ))}
                    </Grid>
                  )}
                </AccordionDetails>
              </Accordion>
            </Box>
          )}

          {tabValue === 2 && (
            <Box>
              <Typography variant="h5" gutterBottom>Machine Learning Analysis</Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <Card>
                    <CardContent>
                      <Typography variant="h6" gutterBottom>Classification Result</Typography>
                      <Box sx={{ textAlign: 'center', my: 3 }}>
                        <Typography variant="h3" color={mlResults.prediction === 'malicious' ? 'error.main' : 'success.main'}>
                          {mlResults.prediction?.toUpperCase() || 'PROCESSING'}
                        </Typography>
                        <Typography variant="h6" color="text.secondary">
                          Confidence: {Math.round((mlResults.confidence || 0) * 100)}%
                        </Typography>
                      </Box>
                      <LinearProgress
                        variant="determinate"
                        value={(mlResults.confidence || 0) * 100}
                        sx={{ height: 10, borderRadius: 5 }}
                      />
                    </CardContent>
                  </Card>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Card>
                    <CardContent>
                      <Typography variant="h6" gutterBottom>Probability Distribution</Typography>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                        <Box sx={{ textAlign: 'center' }}>
                          <Typography variant="h4" color="error.main">
                            <CountUp end={Math.round((mlResults.malicious_probability || 0) * 100)} duration={2} />%
                          </Typography>
                          <Typography variant="body2">Malicious</Typography>
                        </Box>
                        <Box sx={{ textAlign: 'center' }}>
                          <Typography variant="h4" color="success.main">
                            <CountUp end={Math.round((mlResults.benign_probability || 0) * 100)} duration={2} />%
                          </Typography>
                          <Typography variant="body2">Benign</Typography>
                        </Box>
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
            </Box>
          )}

          {tabValue === 3 && (
            <Box>
              <Typography variant="h5" gutterBottom>Network Analysis Report</Typography>
              
              {dynamicAnalysis.network_analysis && (
                <Grid container spacing={3}>
                  {Object.entries(dynamicAnalysis.network_analysis).map(([key, value]) => (
                    <Grid item xs={12} sm={6} key={key}>
                      <Card>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            {key.replace(/_/g, ' ').toUpperCase()}
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            {typeof value === 'object' ? JSON.stringify(value, null, 2) : value}
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                  ))}
                </Grid>
              )}
            </Box>
          )}
        </Box>
      </Paper>
    </Box>
  );
};

export default AnalysisDetail;
