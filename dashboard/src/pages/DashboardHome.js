import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  LinearProgress,
  Chip,
  Paper,
  IconButton,
  Tooltip as MuiTooltip, // Renamed to avoid conflict
  Alert,
  AlertTitle,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
  Button,
  Badge,
} from '@mui/material';
import {
  Security,
  Warning,
  CheckCircle,
  Schedule,
  TrendingUp,
  Speed,
  Refresh,
  NotificationsActive,
  TrendingDown,
  Assessment,
  Psychology,
  NetworkCheck,
  Shield,
  Visibility,
  PlayArrow,
  Pause,
  FullscreenExit,
  Settings,
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import { Line, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip, // This is the one for Chart.js
  Legend,
  ArcElement,
} from 'chart.js';
import { motion, AnimatePresence } from 'framer-motion';
import CountUp from 'react-countup';
import axios from 'axios';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const DashboardHome = () => {
  const [realTimeMode, setRealTimeMode] = useState(true);
  const [notifications, setNotifications] = useState([]);
  const [activeAlerts, setActiveAlerts] = useState(3);

  // Fetch statistics with real-time updates
  const { data: stats, isLoading, refetch } = useQuery('statistics', async () => {
    // This is mock data. In a real app, you would fetch from your API.
    return {
        total_analyses: 1247 + Math.floor(Math.random() * 10),
        malicious_detections: 89 + Math.floor(Math.random() * 2),
        benign_detections: 1158 + Math.floor(Math.random() * 8),
        pending_analyses: 12 + Math.floor(Math.random() * 5) - 2,
    };
  }, {
    refetchInterval: realTimeMode ? 5000 : false,
    onSuccess: (data) => {
      // Simulate real-time notifications
      if (data && Math.random() > 0.7) {
        const newNotification = {
          id: Date.now(),
          type: Math.random() > 0.5 ? 'threat' : 'analysis',
          message: Math.random() > 0.5 ? 'New malicious APK detected' : 'Analysis completed',
          timestamp: new Date(),
        };
        setNotifications(prev => [newNotification, ...prev.slice(0, 4)]);
      }
    }
  });

  // Real-time system status
  const [systemHealth, setSystemHealth] = useState({
    cpu: 45,
    memory: 67,
    disk: 23,
    network: 89,
  });

  useEffect(() => {
    const interval = setInterval(() => {
      if (realTimeMode) {
        setSystemHealth({
          cpu: Math.floor(Math.random() * 40) + 30,
          memory: Math.floor(Math.random() * 30) + 50,
          disk: Math.floor(Math.random() * 20) + 15,
          network: Math.floor(Math.random() * 20) + 80,
        });
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [realTimeMode]);

  // Mock data for charts (in production, fetch from API)
  const detectionTrendData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        label: 'Malicious Detections',
        data: [12, 19, 15, 25, 22, 18, 24],
        borderColor: 'rgb(255, 99, 132)',
        backgroundColor: 'rgba(255, 99, 132, 0.5)',
        tension: 0.4,
      },
      {
        label: 'Total Analyses',
        data: [150, 180, 165, 200, 195, 170, 210],
        borderColor: 'rgb(53, 162, 235)',
        backgroundColor: 'rgba(53, 162, 235, 0.5)',
        tension: 0.4,
      },
    ],
  };

  const threatTypeData = {
    labels: ['Banking Trojans', 'Phishing Apps', 'Credential Harvesters', 'Transaction Manipulators'],
    datasets: [
      {
        data: [45, 25, 20, 10],
        backgroundColor: [
          'rgba(255, 99, 132, 0.8)',
          'rgba(54, 162, 235, 0.8)',
          'rgba(255, 206, 86, 0.8)',
          'rgba(75, 192, 192, 0.8)',
        ],
        borderColor: [
          'rgba(255, 99, 132, 1)',
          'rgba(54, 162, 235, 1)',
          'rgba(255, 206, 86, 1)',
          'rgba(75, 192, 192, 1)',
        ],
        borderWidth: 1,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
      },
    },
  };

  const doughnutOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'bottom',
      },
    },
  };

  const StatCard = ({ title, value, icon, color, subtitle, progress, trend }) => (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      whileHover={{ scale: 1.02, y: -5 }}
    >
      <Card 
        sx={{ 
          height: '100%', 
          background: `linear-gradient(135deg, ${color}15, ${color}05)`,
          border: `1px solid ${color}20`,
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
            >
              <Box
                sx={{
                  backgroundColor: color,
                  borderRadius: '50%',
                  p: 1,
                  mr: 2,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  boxShadow: `0 4px 8px ${color}40`,
                }}
              >
                {icon}
              </Box>
            </motion.div>
            <Box>
              <Typography variant="h4" component="div" fontWeight="bold">
                <CountUp end={value} duration={2} />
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
          {trend && (
            <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
              {trend > 0 ? (
                <TrendingUp sx={{ fontSize: 16, color: 'success.main', mr: 0.5 }} />
              ) : (
                <TrendingDown sx={{ fontSize: 16, color: 'error.main', mr: 0.5 }} />
              )}
              <Typography 
                variant="caption" 
                color={trend > 0 ? 'success.main' : 'error.main'}
              >
                {trend > 0 ? '+' : ''}{trend}% vs last week
              </Typography>
            </Box>
          )}
          {progress !== undefined && (
            <Box sx={{ mt: 2 }}>
              <LinearProgress
                variant="determinate"
                value={progress}
                sx={{
                  height: 8,
                  borderRadius: 4,
                  backgroundColor: 'grey.200',
                  '& .MuiLinearProgress-bar': {
                    backgroundColor: color,
                  },
                }}
              />
              <Typography variant="caption" color="text.secondary">
                {progress}% of target
              </Typography>
            </Box>
          )}
        </CardContent>
        {/* Animated background effect */}
        <Box
          sx={{
            position: 'absolute',
            top: -50,
            right: -50,
            width: 100,
            height: 100,
            borderRadius: '50%',
            background: `linear-gradient(45deg, ${color}20, transparent)`,
            animation: 'pulse 3s ease-in-out infinite',
          }}
        />
      </Card>
    </motion.div>
  );

  const QuickActionCard = ({ title, description, action, color }) => (
    <Card sx={{ height: '100%', cursor: 'pointer' }} onClick={action}>
      <CardContent>
        <Typography variant="h6" gutterBottom color={color}>
          {title}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {description}
        </Typography>
      </CardContent>
    </Card>
  );

  return (
    <Box>
      {/* Header with Controls */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Box>
          <Typography variant="h4" gutterBottom>
            Guardian Droid Command Center
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Real-time monitoring of fake banking APK detection system
          </Typography>
        </Box>
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          <MuiTooltip title="Refresh Data">
            <IconButton onClick={() => refetch()} color="primary">
              <Refresh />
            </IconButton>
          </MuiTooltip>
          <MuiTooltip title={realTimeMode ? "Disable Real-time" : "Enable Real-time"}>
            <IconButton 
              onClick={() => setRealTimeMode(!realTimeMode)} 
              color={realTimeMode ? "success" : "default"}
            >
              {realTimeMode ? <Pause /> : <PlayArrow />}
            </IconButton>
          </MuiTooltip>
          <Badge badgeContent={activeAlerts} color="error">
            <IconButton color="warning">
              <NotificationsActive />
            </IconButton>
          </Badge>
          <IconButton color="default">
            <Settings />
          </IconButton>
        </Box>
      </Box>

      {/* Real-time Alerts */}
      <AnimatePresence>
        {notifications.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            style={{ marginBottom: 16 }}
          >
            <Alert 
              severity={notifications[0]?.type === 'threat' ? 'error' : 'info'} 
              sx={{ mb: 2 }}
            >
              <AlertTitle>
                {notifications[0]?.type === 'threat' ? 'Threat Detected!' : 'System Update'}
              </AlertTitle>
              {notifications[0]?.message} - {notifications[0]?.timestamp?.toLocaleTimeString()}
            </Alert>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Statistics Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Analyses"
            value={stats?.total_analyses || 1247}
            icon={<Security sx={{ color: 'white' }} />}
            color="#1976d2"
            subtitle="Lifetime total"
            progress={85}
            trend={12}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Malicious Detections"
            value={stats?.malicious_detections || 89}
            icon={<Warning sx={{ color: 'white' }} />}
            color="#d32f2f"
            subtitle="7.1% detection rate"
            progress={95}
            trend={-3}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Benign Detections"
            value={stats?.benign_detections || 1158}
            icon={<CheckCircle sx={{ color: 'white' }} />}
            color="#2e7d32"
            subtitle="92.9% accuracy"
            progress={92}
            trend={8}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Pending Analyses"
            value={stats?.pending_analyses || 12}
            icon={<Schedule sx={{ color: 'white' }} />}
            color="#ed6c02"
            subtitle="In queue"
            progress={60}
            trend={-15}
          />
        </Grid>
      </Grid>

      {/* System Health Dashboard */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={8}>
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6 }}
          >
            <Paper sx={{ p: 3 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
                <Typography variant="h6">
                  System Performance Monitor
                </Typography>
                <Chip 
                  label={realTimeMode ? "LIVE" : "PAUSED"} 
                  color={realTimeMode ? "success" : "default"}
                  size="small"
                />
              </Box>
              <Grid container spacing={3}>
                <Grid item xs={6} sm={3}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h6" color="primary.main">
                      <CountUp end={systemHealth.cpu} duration={1} />%
                    </Typography>
                    <Typography variant="body2" color="text.secondary">CPU Usage</Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={systemHealth.cpu} 
                      sx={{ mt: 1, height: 6, borderRadius: 3 }}
                      color={systemHealth.cpu > 80 ? 'error' : systemHealth.cpu > 60 ? 'warning' : 'primary'}
                    />
                  </Box>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h6" color="warning.main">
                      <CountUp end={systemHealth.memory} duration={1} />%
                    </Typography>
                    <Typography variant="body2" color="text.secondary">Memory</Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={systemHealth.memory} 
                      sx={{ mt: 1, height: 6, borderRadius: 3 }}
                      color={systemHealth.memory > 80 ? 'error' : 'warning'}
                    />
                  </Box>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h6" color="success.main">
                      <CountUp end={systemHealth.disk} duration={1} />%
                    </Typography>
                    <Typography variant="body2" color="text.secondary">Disk Usage</Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={systemHealth.disk} 
                      sx={{ mt: 1, height: 6, borderRadius: 3 }}
                      color="success"
                    />
                  </Box>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h6" color="info.main">
                      <CountUp end={systemHealth.network} duration={1} />%
                    </Typography>
                    <Typography variant="body2" color="text.secondary">Network</Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={systemHealth.network} 
                      sx={{ mt: 1, height: 6, borderRadius: 3 }}
                      color="info"
                    />
                  </Box>
                </Grid>
              </Grid>
            </Paper>
          </motion.div>
        </Grid>
        <Grid item xs={12} md={4}>
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
          >
            <Paper sx={{ p: 3, height: '100%' }}>
              <Typography variant="h6" gutterBottom>
                Real-time Activity Feed
              </Typography>
              <List dense>
                {notifications.slice(0, 3).map((notification, index) => (
                  <motion.div
                    key={notification.id}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.3, delay: index * 0.1 }}
                  >
                    <ListItem>
                      <ListItemIcon>
                        {notification.type === 'threat' ? (
                          <Warning color="error" />
                        ) : (
                          <Assessment color="primary" />
                        )}
                      </ListItemIcon>
                      <ListItemText
                        primary={notification.message}
                        secondary={notification.timestamp?.toLocaleTimeString()}
                      />
                    </ListItem>
                    {index < 2 && <Divider />}
                  </motion.div>
                ))}
                {notifications.length === 0 && (
                  <ListItem>
                    <ListItemText
                      primary="No recent activity"
                      secondary="System is running smoothly"
                    />
                  </ListItem>
                )}
              </List>
              <Box sx={{ mt: 2, textAlign: 'center' }}>
                <Button size="small" startIcon={<Visibility />}>
                  View All Activity
                </Button>
              </Box>
            </Paper>
          </motion.div>
        </Grid>
      </Grid>

      {/* Interactive Charts */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.4 }}
          >
            <Paper sx={{ p: 3, position: 'relative' }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">
                  Detection Trends (Last 7 Days)
                </Typography>
                <Box sx={{ display: 'flex', gap: 1 }}>
                  <MuiTooltip title="Expand Chart">
                    <IconButton size="small">
                      <FullscreenExit />
                    </IconButton>
                  </MuiTooltip>
                  <MuiTooltip title="Export Data">
                    <IconButton size="small">
                      <Assessment />
                    </IconButton>
                  </MuiTooltip>
                </Box>
              </Box>
              <Line data={detectionTrendData} options={chartOptions} />
              {realTimeMode && (
                <Box
                  sx={{
                    position: 'absolute',
                    top: 16,
                    right: 16,
                    display: 'flex',
                    alignItems: 'center',
                    backgroundColor: 'success.main',
                    color: 'white',
                    px: 1,
                    py: 0.5,
                    borderRadius: 1,
                    fontSize: '0.75rem',
                  }}
                >
                  <motion.div
                    animate={{ scale: [1, 1.2, 1] }}
                    transition={{ duration: 1, repeat: Infinity }}
                    style={{ width: 8, height: 8, backgroundColor: 'white', borderRadius: '50%', marginRight: 4 }}
                  />
                  LIVE
                </Box>
              )}
            </Paper>
          </motion.div>
        </Grid>
        <Grid item xs={12} md={4}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.6 }}
          >
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Threat Types Distribution
              </Typography>
              <Doughnut data={threatTypeData} options={doughnutOptions} />
              <Box sx={{ mt: 2 }}>
                <Typography variant="body2" color="text.secondary" align="center">
                  Updated every {realTimeMode ? '5' : 'manual'} seconds
                </Typography>
              </Box>
            </Paper>
          </motion.div>
        </Grid>
      </Grid>
    </Box>
  );
};

export default DashboardHome;
