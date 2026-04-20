import matplotlib.pyplot as plt
from PIL import Image

mild = Image.open("degraded/mild/real_034.jpg")
moderate = Image.open("degraded/moderate/real_034.jpg")
severe = Image.open("degraded/severe/real_034.jpg")

fig, axes = plt.subplots(1, 3, figsize=(12, 4))

axes[0].imshow(mild)
axes[0].set_title("(a) Mild")
axes[0].axis("off")

axes[1].imshow(moderate)
axes[1].set_title("(b) Moderate")
axes[1].axis("off")

axes[2].imshow(severe)
axes[2].set_title("(c) Severe")
axes[2].axis("off")

plt.tight_layout()
plt.savefig("figure_3_6_degradation_levels.png", dpi=300)

plt.show()
