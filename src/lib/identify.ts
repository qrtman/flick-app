export type FlowerResult = {
  name: string;
  latinName: string;
  wateringDays: number;
  waterAmount: string;
  lightNeeds: string;
  careTips: string[];
};

export type WasteResult = {
  item: string;
  category: string;
  bin: string;
  instructions: string;
  recyclable: boolean;
};

type IdentifyInput = {
  kind: "flower" | "waste";
  image?: string;
  fileName?: string;
};

const DEMO_WASTE: Record<string, WasteResult> = {
  bottle: {
    item: "Plastic water bottle (PET)",
    category: "Plastic packaging (Envases)",
    bin: "Yellow container (Contenedor amarillo)",
    instructions: "Empty completely, crush to save space, and keep the cap screwed on.",
    recyclable: true,
  },
  cardboard: {
    item: "Cardboard delivery box",
    category: "Paper & cardboard (Papel y cartón)",
    bin: "Blue container (Contenedor azul)",
    instructions: "Flatten the box and remove plastic tape or foam inserts before recycling.",
    recyclable: true,
  },
  glass: {
    item: "Glass jar",
    category: "Glass packaging (Vidrio)",
    bin: "Green igloo (Contenedor verde)",
    instructions: "Empty contents and place the metal lid in the yellow container.",
    recyclable: true,
  },
  organic: {
    item: "Fruit & vegetable scraps",
    category: "Organic waste (Orgánica)",
    bin: "Brown container (Contenedor marrón)",
    instructions: "Use a compostable bag so the building organic bin stays clean.",
    recyclable: true,
  },
};

const DEMO_FLOWERS: Record<string, FlowerResult> = {
  monstera: {
    name: "Swiss Cheese Plant",
    latinName: "Monstera deliciosa",
    wateringDays: 7,
    waterAmount: "Water thoroughly until soil is lightly moist; let top 2–3 cm dry between waterings.",
    lightNeeds: "Bright, indirect Mediterranean light; avoid harsh midday sun.",
    careTips: [
      "Wipe large leaves monthly with a damp cloth to keep dust off.",
      "Rotate the pot every 2 weeks so it grows evenly toward the window.",
      "Use a pot with drainage holes to prevent root rot.",
    ],
  },
  orchid: {
    name: "Moth Orchid",
    latinName: "Phalaenopsis amabilis",
    wateringDays: 8,
    waterAmount: "Soak bark roots in room-temperature water for 10 minutes, then drain completely.",
    lightNeeds: "Bright filtered light near an east- or south-facing window.",
    careTips: [
      "Never leave standing water inside the decorative outer pot.",
      "Trim spent flower spikes above a node to encourage re-blooming.",
      "Keep away from cold AC drafts and direct heating vents.",
    ],
  },
  peace: {
    name: "Peace Lily",
    latinName: "Spathiphyllum wallisii",
    wateringDays: 5,
    waterAmount: "Keep soil lightly moist; leaves gently droop when thirsty.",
    lightNeeds: "Low to medium indirect light — ideal for apartment interiors.",
    careTips: [
      "Mist leaves occasionally during dry summer months.",
      "Use filtered or rested tap water to prevent brown leaf tips.",
      "Feed lightly once a month during spring and summer.",
    ],
  },
};

function offlineFallback(input: IdentifyInput): FlowerResult | WasteResult {
  const hint = (input.fileName ?? "").toLowerCase();
  if (input.kind === "waste") {
    if (hint.includes("card") || hint.includes("box") || hint.includes("paper")) {
      return DEMO_WASTE.cardboard;
    }
    if (hint.includes("glass") || hint.includes("jar") || hint.includes("wine")) {
      return DEMO_WASTE.glass;
    }
    if (hint.includes("food") || hint.includes("fruit") || hint.includes("org") || hint.includes("banana")) {
      return DEMO_WASTE.organic;
    }
    return DEMO_WASTE.bottle;
  }

  if (hint.includes("orchid")) return DEMO_FLOWERS.orchid;
  if (hint.includes("lily") || hint.includes("peace")) return DEMO_FLOWERS.peace;
  return DEMO_FLOWERS.monstera;
}

export async function identifyImage(input: IdentifyInput): Promise<FlowerResult | WasteResult> {
  const apiKey = import.meta.env.VITE_OPENAI_API_KEY as string | undefined;

  if (!apiKey || !input.image) {
    await new Promise((r) => setTimeout(r, 650));
    return offlineFallback(input);
  }

  const prompt =
    input.kind === "flower"
      ? 'Identify the plant or flower in this photo. Return JSON with keys: name, latinName, wateringDays (number), waterAmount, lightNeeds, careTips (array of 3 short strings).'
      : 'Identify the waste item in this photo and explain how to sort it in Spain (yellow=plastic/cans, blue=paper/cardboard, green=glass, brown=organic, grey=residual). Return JSON with keys: item, category, bin, instructions, recyclable (boolean).';

  const res = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${apiKey}`,
    },
    body: JSON.stringify({
      model: "gpt-4o-mini",
      response_format: { type: "json_object" },
      messages: [
        {
          role: "user",
          content: [
            { type: "text", text: prompt },
            { type: "image_url", image_url: { url: input.image } },
          ],
        },
      ],
    }),
  });

  if (!res.ok) {
    return offlineFallback(input);
  }

  const data = (await res.json()) as {
    choices?: Array<{ message?: { content?: string } }>;
  };
  const content = data.choices?.[0]?.message?.content;
  if (!content) return offlineFallback(input);
  return JSON.parse(content) as FlowerResult | WasteResult;
}
