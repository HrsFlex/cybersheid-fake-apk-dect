import React from 'react';
import {
  Drawer,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  ListItemButton,
  Divider,
  Box,
  Typography,
} from '@mui/material';
import {
  Dashboard,
  Assessment,
  Upload,
  BarChart,
  Security,
  Settings,
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';

const drawerWidth = 240;

const menuItems = [
  {
    text: 'Dashboard',
    icon: <Dashboard />,
    path: '/dashboard',
  },
  {
    text: 'Analyses',
    icon: <Assessment />,
    path: '/analyses',
  },
  {
    text: 'Upload APK',
    icon: <Upload />,
    path: '/upload',
  },
  {
    text: 'Statistics',
    icon: <BarChart />,
    path: '/statistics',
  },
];

const Sidebar = ({ open, onToggle }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const handleNavigation = (path) => {
    navigate(path);
  };

  return (
    <Drawer
      variant="persistent"
      anchor="left"
      open={open}
      sx={{
        width: drawerWidth,
        flexShrink: 0,
        '& .MuiDrawer-paper': {
          width: drawerWidth,
          boxSizing: 'border-box',
          mt: 8,
        },
      }}
    >
      <Box sx={{ overflow: 'auto' }}>
        {/* Header */}
        <Box sx={{ p: 2, textAlign: 'center' }}>
          <Security sx={{ fontSize: 40, color: 'primary.main', mb: 1 }} />
          <Typography variant="h6" color="primary">
            Guardian Droid
          </Typography>
          <Typography variant="body2" color="text.secondary">
            APK Detection System
          </Typography>
        </Box>

        <Divider />

        {/* Navigation Menu */}
        <List>
          {menuItems.map((item) => (
            <ListItem key={item.text} disablePadding>
              <ListItemButton
                selected={location.pathname === item.path}
                onClick={() => handleNavigation(item.path)}
                sx={{
                  '&.Mui-selected': {
                    backgroundColor: 'primary.light',
                    '&:hover': {
                      backgroundColor: 'primary.light',
                    },
                  },
                }}
              >
                <ListItemIcon
                  sx={{
                    color: location.pathname === item.path ? 'primary.main' : 'inherit',
                  }}
                >
                  {item.icon}
                </ListItemIcon>
                <ListItemText 
                  primary={item.text}
                  sx={{
                    '& .MuiListItemText-primary': {
                      fontWeight: location.pathname === item.path ? 600 : 400,
                    },
                  }}
                />
              </ListItemButton>
            </ListItem>
          ))}
        </List>

        <Divider />

        {/* System Status */}
        <Box sx={{ p: 2 }}>
          <Typography variant="subtitle2" color="text.secondary" gutterBottom>
            System Status
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
            <Box
              sx={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                backgroundColor: 'success.main',
                mr: 1,
              }}
            />
            <Typography variant="body2">API Gateway</Typography>
          </Box>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
            <Box
              sx={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                backgroundColor: 'success.main',
                mr: 1,
              }}
            />
            <Typography variant="body2">Static Analyzer</Typography>
          </Box>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
            <Box
              sx={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                backgroundColor: 'success.main',
                mr: 1,
              }}
            />
            <Typography variant="body2">Dynamic Analyzer</Typography>
          </Box>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <Box
              sx={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                backgroundColor: 'success.main',
                mr: 1,
              }}
            />
            <Typography variant="body2">ML Service</Typography>
          </Box>
        </Box>

        <Divider />

        {/* Quick Stats */}
        <Box sx={{ p: 2 }}>
          <Typography variant="subtitle2" color="text.secondary" gutterBottom>
            Today's Stats
          </Typography>
          <Typography variant="body2" gutterBottom>
            📊 Total Analyses: 1,247
          </Typography>
          <Typography variant="body2" gutterBottom>
            🚨 Malicious: 89 (7.1%)
          </Typography>
          <Typography variant="body2" gutterBottom>
            ✅ Benign: 1,158 (92.9%)
          </Typography>
          <Typography variant="body2">
            ⚡ Avg. Processing: 2.3 min
          </Typography>
        </Box>
      </Box>
    </Drawer>
  );
};

export default Sidebar;
