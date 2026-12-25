{ The screen of the original, without a screen: the text is as wide as it needs. }
unit Crt;
interface
var
  WindMin, WindMax: Word;
  CheckSnow: Boolean;
function ReadKey: Char;
procedure Window(X1, Y1, X2, Y2: Byte);
procedure GotoXY(X, Y: Byte);
function WhereX: Byte;
function WhereY: Byte;
procedure ClrScr;
procedure TextColor(Color: Byte);
procedure TextBackground(Color: Byte);
procedure Delay(MS: Word);
procedure Sound(Hz: Word);
procedure NoSound;
implementation
function ReadKey: Char; begin ReadKey := 'N' end;
procedure Window(X1, Y1, X2, Y2: Byte); begin end;
procedure GotoXY(X, Y: Byte); begin end;
function WhereX: Byte; begin WhereX := 1 end;
function WhereY: Byte; begin WhereY := 1 end;
procedure ClrScr; begin end;
procedure TextColor(Color: Byte); begin end;
procedure TextBackground(Color: Byte); begin end;
procedure Delay(MS: Word); begin end;
procedure Sound(Hz: Word); begin end;
procedure NoSound; begin end;
begin
  WindMin := 0;
  WindMax := 255;
end.
