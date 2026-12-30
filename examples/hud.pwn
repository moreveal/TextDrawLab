// Static single-player preview of the HUD at 76%.
// One global panel; each player's value, bar and caption are independent.
#define LEFT 173.0
#define TOP 167.0
#define BAR_WIDTH 252.0
#define FILL 0.76
new Text:Panel[4];
new PlayerText:Health[MAX_PLAYERS][3];

stock CreatePanel()
{
    Panel[0] = TextDrawCreate(LEFT, TOP, "LD_SPAC:white");
    TextDrawFont(Panel[0], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawTextSize(Panel[0], 294.0, 114.0);
    TextDrawColour(Panel[0], 0x0B2029FF);

    Panel[1] = TextDrawCreate(LEFT, TOP, "LD_SPAC:white");
    TextDrawFont(Panel[1], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawTextSize(Panel[1], 4.0, 114.0);
    TextDrawColour(Panel[1], 0x5DDBCCFF);

    Panel[2] = TextDrawCreate(LEFT + 21.0, TOP + 17.0, "VEHICLE HEALTH");
    TextDrawFont(Panel[2], TEXT_DRAW_FONT_2);
    TextDrawLetterSize(Panel[2], 0.43, 2.3);
    TextDrawColour(Panel[2], 0xFFF0D7FF);
    TextDrawSetProportional(Panel[2], true);
    TextDrawSetShadow(Panel[2], 0);

    Panel[3] = TextDrawCreate(LEFT + 21.0, TOP + 60.0, "LD_SPAC:white");
    TextDrawFont(Panel[3], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawTextSize(Panel[3], BAR_WIDTH, 8.0);
    TextDrawColour(Panel[3], 0x233F4AFF);
}

stock CreateHealth(playerid)
{
    Health[playerid][0] = CreatePlayerTextDraw(playerid, LEFT + 273.0, TOP + 15.0, "76%");
    PlayerTextDrawAlignment(playerid, Health[playerid][0], TEXT_DRAW_ALIGN_RIGHT);
    PlayerTextDrawFont(playerid, Health[playerid][0], TEXT_DRAW_FONT_2);
    PlayerTextDrawLetterSize(playerid, Health[playerid][0], 0.48, 2.6);
    PlayerTextDrawSetProportional(playerid, Health[playerid][0], false);
    PlayerTextDrawSetShadow(playerid, Health[playerid][0], 0);
    PlayerTextDrawColour(playerid, Health[playerid][0], 0x5DDBCCFF);

    // Anchor the bar on the right, grow towards the left using a negative width.
    Health[playerid][1] = CreatePlayerTextDraw(playerid, LEFT + 273.0, TOP + 60.0, "LD_SPAC:white");
    PlayerTextDrawFont(playerid, Health[playerid][1], TEXT_DRAW_FONT_SPRITE_DRAW);
    PlayerTextDrawTextSize(playerid, Health[playerid][1], -(BAR_WIDTH * FILL), 8.0);
    PlayerTextDrawColour(playerid, Health[playerid][1], 0x5DDBCCFF);

    Health[playerid][2] = CreatePlayerTextDraw(playerid, LEFT + 21.0, TOP + 79.0, "INFERNUS   /   411");
    PlayerTextDrawFont(playerid, Health[playerid][2], TEXT_DRAW_FONT_2);
    PlayerTextDrawLetterSize(playerid, Health[playerid][2], 0.26, 1.4);
    PlayerTextDrawSetProportional(playerid, Health[playerid][2], true);
    PlayerTextDrawSetShadow(playerid, Health[playerid][2], 0);
    PlayerTextDrawColour(playerid, Health[playerid][2], 0x92B1B6FF);
}
