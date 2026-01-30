# Guide d'Intégration Frontend pour les Recommandations

Ce guide explique comment utiliser l'API de recommandation dans votre application frontend.

## 1. Suivi des interactions utilisateur

Pour que le système puisse apprendre, vous devez envoyer les interactions de l'utilisateur à l'API.

```javascript
async function trackInteraction(productId, type) {
  // type peut être 'VIEW', 'CART', ou 'PURCHASE'
  const response = await fetch('/api/interactions/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${accessToken}`
    },
    body: JSON.stringify({
      product: productId,
      interaction_type: type
    })
  });
  return response.json();
}

// Exemple d'utilisation sur une fiche produit
trackInteraction(42, 'VIEW');

// Exemple d'utilisation lors de l'ajout au panier
trackInteraction(42, 'CART');
```

## 2. Affichage des recommandations

Récupérez les recommandations personnalisées pour l'utilisateur connecté.

```javascript
async function fetchRecommendations() {
  const response = await fetch('/api/recommendations/?limit=4', {
    headers: {
      'Authorization': `Bearer ${accessToken}`
    }
  });
  const recommendations = await response.json();
  displayRecommendations(recommendations);
}

function displayRecommendations(products) {
  const container = document.getElementById('recommendations-container');
  container.innerHTML = products.map(product => `
    <div class="product-card">
      <img src="${product.image_url}" alt="${product.name}">
      <h3>${product.name}</h3>
      <p>${product.price} €</p>
      <button onclick="addToCart(${product.id})">Ajouter au panier</button>
    </div>
  `).join('');
}
```

## 3. Bonnes pratiques

- **Lazy Loading**: Chargez les recommandations après le contenu principal de la page pour ne pas ralentir le rendu initial.
- **Fallbacks**: Le système renvoie des produits populaires ou aléatoires si l'utilisateur n'a pas encore assez d'historique. Prévoyez toujours un affichage par défaut.
- **Cache**: Vous pouvez mettre en cache les recommandations pendant une session utilisateur si elles ne changent pas fréquemment.
