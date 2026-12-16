import React, { Component } from 'react';
import Container from '@mui/material/Container';
import Box from '@mui/material/Box';
import ToggleButton from '@mui/material/ToggleButton';
import ToggleButtonGroup from '@mui/material/ToggleButtonGroup';

import { getDistance } from 'geolib';

import RestaurantComponent from './Restaurant';
import LoadingCircleComponent from './LoadingCircle';
import { config } from './Constants'

function formatDateYYYYMMDD(date) {
  if (!date) {
    return null;
  }
  const year = date.getFullYear();
  const month = ("0" + (date.getMonth() + 1)).slice(-2);
  const day = ("0" + date.getDate()).slice(-2);
  return `${year}-${month}-${day}`;
}

class RestaurantListComponent extends Component {
  constructor(props) {
    super(props);

    this.state = {
      isLoading: true,
      restaurantDetailMap: {},
      todaysMenusMap: {},
      originDetailMap: {},
      selectedOrigin: "office"
    };
  }

  componentDidMount() {
    Promise.all([fetch(config.API_URL + '/api/origins'), fetch(config.API_URL + '/api/restaurants'), fetch(config.API_URL + '/api/menus?day=' + formatDateYYYYMMDD(this.props.selectedDay))])
      .then(([responseOrigins, responseRestaurants, responseMenus]) => {
        return Promise.all([responseOrigins.json(), responseRestaurants.json(), responseMenus.json()])
      })
      .then(([responseOrigins, responseRestaurants, responseMenus]) => {
        // Setup origin label -> detail map
        const originDetailMap = {}
        for (const originObject of responseOrigins.origins.values()) {
          originDetailMap[originObject.label] = { name: originObject.name, latitude: originObject.latitude, longitude: originObject.longitude }
        }
        // Setup restaurant label -> detail map
        const restaurantDetailMap = {}
        for (const restaurantObject of responseRestaurants.restaurants.values()) {
          restaurantDetailMap[restaurantObject.label] = { name: restaurantObject.name, latitude: restaurantObject.latitude, longitude: restaurantObject.longitude }
        }
        // Setup restaurant label -> menus map
        // Setup restaurant metadata label -> menus metadata (day, url)
        const todaysMenusMap = {}
        const todaysMenusMetadata = {}
        for (const menuObject of responseMenus.menus) {
          todaysMenusMap[menuObject.restaurant] = menuObject.menu
          todaysMenusMetadata[menuObject.restaurant] = {
            // using ?. so that when sync fails, app won't crash
            "day": menuObject?.menu_metadata?.day,
            "url": menuObject?.menu_metadata?.url,
          }
        }
        this.setState({ restaurantDetailMap: restaurantDetailMap,
                        todaysMenusMap: todaysMenusMap,
                        todaysMenusMetadata: todaysMenusMetadata,
                        originDetailMap: originDetailMap,
                        isLoading: false })
      });
  }

  render() {
    const { isLoading, restaurantDetailMap, todaysMenusMap, originDetailMap, selectedOrigin, todaysMenusMetadata } = this.state;
    if (isLoading || todaysMenusMap.length === 0) {
      return (
        <Container maxWidth="md">
          <LoadingCircleComponent />
        </Container>
      );
    }
    let originLocation = originDetailMap[selectedOrigin] || Object.values(originDetailMap)[0]
    if (this.props.userLocation !== null) {  // Real position available
      originLocation = this.props.userLocation
    }
    // Calculate current distances
    const restaurantDistanceMap = {}
    for (const restaurant in restaurantDetailMap) {
      restaurantDistanceMap[restaurant] = getDistance(
        { latitude: originLocation.latitude, longitude: originLocation.longitude},
        { latitude: restaurantDetailMap[restaurant].latitude, longitude: restaurantDetailMap[restaurant].longitude})
    }
    // Sort restaurants
    const sortedRestaurants = Object.keys(restaurantDistanceMap)
    sortedRestaurants.sort((a, b) => {
      return restaurantDistanceMap[a] - restaurantDistanceMap[b]
    })

    const restaurantPanels = []
    for (const restaurant of sortedRestaurants) {
      restaurantPanels.push(<RestaurantComponent key={restaurant} detail={restaurantDetailMap[restaurant]} distance={restaurantDistanceMap[restaurant]} menu={todaysMenusMap[restaurant]} metadata={todaysMenusMetadata[restaurant]}/>)
    }
    return (
      <Container maxWidth="md">
        {this.props.userLocation === null && Object.keys(originDetailMap).length > 1 ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', mb: 2 }}>
            <ToggleButtonGroup
                value={selectedOrigin}
                exclusive
                size="small"
                onChange={(_, newOrigin) => { if (newOrigin !== null) { this.setState({ selectedOrigin: newOrigin }) } }}
                aria-label="Výchozí místo"
            >
              {Object.entries(originDetailMap).map(([label, detail]) => (
                <ToggleButton key={label} value={label} aria-label={detail.name}>{detail.name}</ToggleButton>
              ))}
            </ToggleButtonGroup>
          </Box>
        ) : (null)}
        {restaurantPanels}
      </Container>
    );
  }
}

export default RestaurantListComponent;
