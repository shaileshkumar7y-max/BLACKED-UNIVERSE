const P='bu-newproduct-', A='bu-art-', M='bu-artv2-';
const products=[
['signature','Black Lace Signature','Lace',P+'black-lace-detail-v4.webp','Signature design with delicate lace accents.','XS,S,M,L,XL'],
['comfort','Everyday Comfort','Everyday',P+'blxcked-comfort-detail.webp','Comfort-led essentials for everyday wear.','XS,S,M,L,XL'],
['pink','Pink Lace Campaign','Lace',P+'pink-lace-detail-v4.webp','Soft pastel colours and lace detailing.','XS,S,M,L,XL'],
['newlace','New Lace Boutique','Lace',P+'new-lace-boutique-detail.webp','Boutique-inspired detailing and a soft colour palette.','XS,S,M,L'],
['vanity','Lace Vanity Collection','Signature',P+'lace-collection-vanity.webp','A considered collection of lace styling concepts.','S,M,L,XL'],
['runway','Runway Editorial','Signature',P+'blxcked-runway-detail.webp','A statement runway-inspired fashion silhouette.','XS,S,M,L'],
['boutique','Boutique Editorial','Signature',P+'blxcked-boutique-detail.webp','Tailored black and red editorial styling.','S,M,L,XL'],
['elegance','Black Elegance','Modest',P+'black-elegance-fashion.webp','A minimal black fashion direction with elegant layers.','S,M,L,XL'],
['royal','Royal Palace Heritage','Heritage',P+'royal-palace-saree.webp','A traditional gold-toned heritage campaign.','S,M,L,XL'],
['campaign','Active Confidence','Everyday','bu-game-innerwear-campaign-01.webp','Coordinated active-inspired campaign looks.','S,M,L,XL']
].map(([id,title,category,image,description,sizes])=>({id:'p-'+id,title,category,image,description,sizes:sizes.split(','),type:'product'}));
const art=[
['sepia','Antique Sepia Figure Study','Classical',A+'antique-sepia-study.webp','Academic drawing plate: gesture and proportion.','Art-'],
['anatomy','Academic Figure Studies','Drawing',A+'artwork-15.webp','A curated sheet of figure drawing and gesture references.','Art-'],
['atelier','Draped Atelier Portrait','Portrait',A+'artwork-27.webp','An editorial portrait with warm atelier lighting.','Art-'],
['graphite','Vintage Graphite Study','Drawing',A+'vintage-graphite-study.webp','Portrait, expression and figure-study reference sheet.','Art-'],
['relief','The Pleiades','Classical',M+'13070.webp','Elihu Vedder, 1885 · Oil on canvas (Met).','Art-v2-'],
['marble','Three Graces','Sculpture',M+'256403.webp','Marble statue group, 2nd century CE (Met).','Art-v2-'],
['drawing','Seated Giant','Drawing',M+'334002.webp','Francisco de Goya, by 1818 · Aquatint (Met).','Art-v2-'],
['painting','The Toilette of Venus','Classical',M+'435739.webp','François Boucher, 1751 · Oil on canvas (Met).','Art-v2-'],
['landscape','Alexander Rescued from the River','Classical',M+'437784.webp','Pietro Testa, ca. 1650 · Oil on canvas (Met).','Art-v2-'],
['cabinet','Paint Box with Nude Study','Classical',M+'835151.webp','Helena de Kay, ca. 1871 · Oil on wood (Met).','Art-v2-']
].map(([id,title,category,image,description,source])=>({id:'a-'+id,title,category,image,description,source,type:'art',museum:source==='Art-v2-'?image.match(/(\d+)\.webp$/)[1]:null}));
const modules=[
['Shop','shop.html','bu-newproduct-black-lace-detail-v4.webp','Browse the fashion catalogue'],
['Art Gallery','art.html','bu-art-artwork-27.webp','Explore curated art and museum studies'],
['Game House','worlds.html#games',null,'Phase 4 · planned'],
['Reality Show','worlds.html#show',null,'Phase 4 · planned'],
['AI Characters','worlds.html#characters',null,'Phase 5 · planned'],
['Creative Lab','worlds.html#create',null,'Phase 5 · planned'],
['Wellness','guide.html','bu-newproduct-lingerie-fit-guide.webp','Fit and care guide'],
['My Universe','saved.html',null,'Your saved collections']
];
